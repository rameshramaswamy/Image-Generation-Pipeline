from celery import Celery
import httpx
import os

from z_image_api_shell.src.services.state_service import StateOrchestrator
from ..db.models import JobStatus
import asyncio
from ..services.websocket_manager import ws_manager
from ..services.circuit_breaker import circuit_breaker
redis_client = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"), decode_responses=True)
orchestrator = StateOrchestrator(redis_client)

celery_app = Celery("image_tasks", broker=os.getenv("REDIS_URL"))

@celery_app.task(bind=True, max_retries=5, autoretry_for=(Exception,), retry_backoff=True)
def process_image_generation(self, job_id, params):
    """
    Orchestrates the call to Phase 2 Worker and manages stage updates.
    """
    from ..services.state_service import update_job_status
    from ..services.webhook_service import notify_client
    
    try:
        
        if not circuit_breaker.is_available():
            raise Exception("GPU_CLUSTER_UNAVAILABLE")
        user_id = params["user_id"]
        
        def update_and_broadcast(status, url=None):
            # Update DB state
            sync_update_db(job_id, status, url)
            
            # Push to Websocket (Via a helper to run async in sync Celery)
            loop = asyncio.get_event_loop()
            loop.run_until_complete(ws_manager.broadcast_to_user(user_id, {
                "job_id": job_id,
                "status": status,
                "image_url": url
            }))


        orchestrator.set_job_progress(job_id, 20)
        # Stage: Update to Processing
        update_and_broadcast("PROCESSING_BASE")
        orchestrator.set_job_progress(job_id, 50)
        # Call RunPod/Serverless API (The Phase 2 Worker)
        # In an enterprise setup, this would use a secure API Key
        runpod_url = f"https://api.runpod.ai/v2/{os.getenv('RUNPOD_ENDPOINT')}/run"
        headers = {"Authorization": f"Bearer {os.getenv('RUNPOD_API_KEY')}"}
        
        # Trigger Job
        response = httpx.post(runpod_url, json={"input": params}, headers=headers, timeout=30)
        runpod_job = response.json()
        
        # Poll for completion (simplified for iteration)
        # Note: In production, use RunPod webhooks to avoid polling
        result = poll_runpod_result(runpod_job['id'])
        
        # Success Persistence
        update_and_broadcast("COMPLETED", result['image_url'])
        orchestrator.set_job_progress(job_id, 100)
        # Trigger Webhook
        if params.get("webhook_url"):
            notify_client(params["webhook_url"], {"job_id": job_id, "status": "COMPLETED", "url": result['image_url']})
            
    except Exception as exc:
        error_type = classify_error(exc) # Custom logic
        
        if error_type == "TRANSIENT": # e.g., Network, GPU Busy
            raise self.retry(exc=exc, countdown=5)
        elif error_type == "TERMINAL": # e.g., NSFW, Invalid Prompt
            update_job_status(job_id, "FAILED", error="Content Violation")
        else:
            # Move to a manual review queue for developers
            send_to_dead_letter_queue(job_id, str(exc))