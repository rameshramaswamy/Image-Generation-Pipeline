import json
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
import redis.asyncio as redis

class IdempotencyMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, redis_url: str):
        super().__init__(app)
        self.redis = redis.from_url(redis_url)

    async def dispatch(self, request: Request, call_next):
        if request.method != "POST":
            return await call_next(request)

        idempotency_key = request.headers.get("X-Idempotency-Key")
        if not idempotency_key:
            return await call_next(request)

        # 1. Check if key exists
        cached_response = await self.redis.get(f"idempotency:{idempotency_key}")
        if cached_response:
            data = json.loads(cached_response)
            return Response(
                content=json.dumps(data["body"]),
                status_code=data["status_code"],
                media_type="application/json",
                headers={"X-Cache": "Idempotency-Hit"}
            )

        # 2. Process request
        response = await call_next(request)

        # 3. Cache the result if successful
        if response.status_code == 200:
            # We would need to capture the response body here in a real impl
            pass 

        return response