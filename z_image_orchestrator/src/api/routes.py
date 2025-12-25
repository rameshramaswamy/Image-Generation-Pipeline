from http.client import HTTPException
import uuid
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from z_image_orchestrator.src.tasks.generation_task import process_image_generation
from ..services.credit_service import CreditService
from ..services.websocket_manager import ws_manager
from ..db.session import get_db 
from fastapi_limiter.depends import RateLimiter

router = APIRouter()

@router.post("/generate", dependencies=[Depends(RateLimiter(times=10, seconds=60))])
async def create_job(request: JobRequest, idempotency_key: str = Header(None)):
    if idempotency_key:
        # OPTIMIZATION: Check if this exact request was already processed
        existing_job_id = redis.get(f"idempotency:{idempotency_key}")
        if existing_job_id:
            return {"job_id": existing_job_id, "status": "ALREADY_QUEUED", "cached": True}

    job_id = str(uuid.uuid4())
    process_generation.delay(job_id, {"face_url": face_url, ...})
    if idempotency_key:
        redis.setex(f"idempotency:{idempotency_key}", 86400, job_id)
    return {"job_id": job_id, "status": "QUEUED"}

@router.websocket("/ws/{user_id}")
async def status_websocket(websocket: WebSocket, user_id: str):
    await ws_manager.connect(websocket, user_id)
    try:
        while True:
            await websocket.receive_text() # Keep connection alive
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, user_id)