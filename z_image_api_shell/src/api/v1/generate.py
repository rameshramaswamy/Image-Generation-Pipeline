import time
import uuid
import logging
from typing import Optional
from fastapi import APIRouter, Depends, Header, HTTPException, BackgroundTasks, status
from fastapi_limiter.depends import RateLimiter

# Internal imports from previous steps
from src.schemas.generation import GenerationRequest, GenerationResponse, JobStatusResponse
from src.core.security import verify_token
from src.core.api_key import get_api_key
from src.services.audit_service import AuditService
from src.middleware.idempotency import IdempotencyMiddleware


# In a real setup, this would be a client that pushes to Redis/Celery
from z_image_api_shell.src.services.state_service import StateOrchestrator
from z_image_orchestrator.src.tasks.generation_task import process_image_generation

redis_client = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"), decode_responses=True)
orchestrator = StateOrchestrator(redis_client)

logger = logging.getLogger("API_Generate")
router = APIRouter(prefix="/v1", tags=["Generation"])

async def get_current_user_flexible(
    jwt_user: Optional[dict] = Depends(verify_token),
    api_user: Optional[dict] = Depends(get_api_key)
):
    """
    Composite dependency: Supports both JWT (Web/Mobile) and API Keys (M2M).
    """
    user = api_user or jwt_user
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required: Provide a valid JWT or API Key."
        )
    return user

@router.post(
    "/generate", 
    response_model=GenerationResponse,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(RateLimiter(times=10, seconds=60))] # Rate Limit
)
async def start_generation(
    request_data: GenerationRequest,
    background_tasks: BackgroundTasks,
    user: dict = Depends(get_current_user_flexible),
    x_idempotency_key: Optional[str] = Header(None, alias="X-Idempotency-Key")
):
    """
    Enterprise-Grade Generation Entrypoint.
    
    1. **Idempotency Guard**: Checks if the request was already submitted.
    2. **Audit Logging**: Captures request metadata asynchronously.
    3. **Orchestration**: Queues the 7-stage pipeline for the GPU workers.
    """
    start_time = time.perf_counter()
    user_id = user.get("user_id")
    is_pro = user.get("tier") == "pro" or user.get("tier") == "enterprise"

    # --- 1. Idempotency Check ---
    # Note: The middleware handles the cache lookup. If we reach here, it's a new key.
    # We generate a Job ID immediately.
    job_id = f"job_{uuid.uuid4().hex}"

    try:
        # --- 2. Orchestration Handoff ---
        # We prepare the task payload
        task_payload = {
            "user_id": user_id,
            "prompt": request_data.prompt,
            "outfit_prompt": request_data.outfit_prompt,
            "face_url": str(request_data.face_url),
            "pose_url": str(request_data.pose_url),
            "seed": request_data.seed,
            "target_part": request_data.target_part,
            "priority": is_pro
        }

        # Push to Celery (Phase 3 Orchestrator)
        # We use .apply_async to specify the queue based on the user tier
        queue_name = "high_priority" if is_pro else "default"
        
        process_image_generation.apply_async(
            args=[job_id, task_payload],
            queue=queue_name,
            task_id=job_id # Match Task ID with Job ID for traceability
        )

        # --- 3. Audit & Observability ---
        latency_ms = (time.perf_counter() - start_time) * 1000
        background_tasks.add_task(
            AuditService.log_request,
            user_id=user_id,
            endpoint="/v1/generate",
            payload=request_data.dict(),
            status_code=202,
            latency_ms=latency_ms
        )

        # --- 4. Return Enterprise Response ---
        return GenerationResponse(
            job_id=job_id,
            status="QUEUED",
            estimated_wait_time=5 if is_pro else 25
        )

    except Exception as e:
        logger.error(f"Failed to queue job for user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The generation engine is currently congested. Please try again."
        )



@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(verify_token) # Re-using Phase 4 Security
):
    """
    Poll job status with sub-millisecond response time.
    Secured: Users can only see their own jobs.
    """
    user_id = current_user["user_id"]
    
    job_data = orchestrator.get_job_status(db, job_id, user_id)
    
    if not job_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found or access denied."
        )

    # Fetch real-time progress from Redis (if job is not COMPLETED)
    progress = 0
    if job_data["status"] not in ["COMPLETED", "FAILED"]:
        p = redis_client.hget(f"job_progress:{job_id}", "percent")
        progress = int(p) if p else 0

    return JobStatusResponse(
        job_id=job_data["job_id"],
        status=job_data["status"],
        output_url=job_data.get("output_url"),
        error=job_data.get("error"),
        progress=progress,
        created_at=job_data["created_at"],
        updated_at=job_data["updated_at"]
    )