import hmac
import hashlib
import json
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

class WebhookService:
    def __init__(self, secret: str):
        self.secret = secret.encode()

    def _generate_signature(self, payload: dict) -> str:
        """Standard HMAC-SHA256 signature for payload verification."""
        msg = json.dumps(payload, sort_keys=True).encode()
        return hmac.new(self.secret, msg, hashlib.sha256).hexdigest()

    @retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=4, max=60))
    async def deliver(self, url: str, payload: dict):
        """At-least-once delivery with exponential backoff."""
        headers = {
            "Content-Type": "application/json",
            "X-Signature-SHA256": self._generate_signature(payload),
            "User-Agent": "Z-Image-Platform/1.0"
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers, timeout=10.0)
            response.raise_for_status()