import logging
import datetime
import json

logger = logging.getLogger("AuditTrail")

class AuditService:
    @staticmethod
    async def log_request(
        user_id: str, 
        endpoint: str, 
        payload: dict, 
        status_code: int,
        latency_ms: float
    ):
        audit_entry = {
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "user_id": user_id,
            "endpoint": endpoint,
            "status_code": status_code,
            "latency_ms": latency_ms,
            "payload_summary": {k: v for k, v in payload.items() if "url" in k or "prompt" in k}
        }
        # In production: Write to a dedicated Audit SQL Table or ELK Stack
        logger.info(f"AUDIT_LOG: {json.dumps(audit_entry)}")