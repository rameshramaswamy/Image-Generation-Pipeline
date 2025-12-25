import json
import redis
import logging
from typing import Optional
from sqlalchemy.orm import Session
from ..db.models import GenerationJob, JobStatus

logger = logging.getLogger("StateOrchestrator")

class StateOrchestrator:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.cache_ttl = 3600  # 1 hour for active job caching

    def get_job_status(self, db: Session, job_id: str, user_id: str) -> Optional[dict]:
        """
        Enterprise Read-Through Strategy:
        1. Check Redis (O(1) Speed)
        2. Fallback to PostgreSQL (Persistence)
        3. Re-hydrate Redis if found in DB
        """
        cache_key = f"job_status:{job_id}"
        
        # --- 1. Try Cache ---
        cached_data = self.redis.get(cache_key)
        if cached_data:
            job_data = json.loads(cached_data)
            # Security Check: Ensure user owns the job
            if job_data.get("user_id") == user_id:
                return job_data
            else:
                logger.warning(f"Unauthorized access attempt to job {job_id} by user {user_id}")
                return None

        # --- 2. Try Database ---
        job = db.query(GenerationJob).filter(
            GenerationJob.id == job_id,
            GenerationJob.user_id == user_id
        ).first()

        if not job:
            return None

        # --- 3. Re-hydrate Cache ---
        job_data = {
            "job_id": job.id,
            "user_id": job.user_id,
            "status": job.status,
            "output_url": job.output_url,
            "error": job.error_message,
            "created_at": job.created_at.isoformat(),
            "updated_at": job.updated_at.isoformat()
        }
        self.redis.setex(cache_key, self.cache_ttl, json.dumps(job_data))
        
        return job_data

    def set_job_progress(self, job_id: str, progress: int):
        """Used by the GPU worker/Celery to push progress updates."""
        # We only update Redis for progress to avoid DB write-saturation
        orchestrator.set_job_progress(job_id, 20)