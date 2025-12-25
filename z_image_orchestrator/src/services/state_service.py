import redis
import json
from ..db.models import JobStatus

class StateOrchestrator:
    def __init__(self, db_session, redis_client: redis.Redis):
        self.db = db_session
        self.redis = redis_client
        self.ttl = 86400  # 24 hour cache for status lookups

    def update_job_status(self, job_id: str, status: JobStatus, output_url: str = None):
        """
        OPTIMIZATION: Dual-write strategy. 
        Postgres = Source of Truth | Redis = High-speed Read Mirror
        """
        # 1. Update Postgres (Async or Sync)
        job = self.db.query(GenerationJob).filter(GenerationJob.id == job_id).first()
        job.status = status
        if output_url: job.output_url = output_url
        self.db.commit()

        # 2. Mirror to Redis for O(1) status lookups
        cache_payload = {
            "status": status,
            "output_url": output_url,
            "updated_at": str(job.updated_at)
        }
        self.redis.setex(f"job_status:{job_id}", self.ttl, json.dumps(cache_payload))

    def get_status_fast(self, job_id: str):
        """Served directly from Redis to protect DB IOPS."""
        cached = self.redis.get(f"job_status:{job_id}")
        return json.loads(cached) if cached else None