import redis.asyncio as redis
from fastapi import FastAPI
from fastapi_limiter import FastAPILimiter
import os

async def init_limiter():
    redis_instance = redis.from_url(
        os.getenv("REDIS_URL", "redis://localhost:6379"), 
        encoding="utf-8", 
        decode_responses=True
    )
    await FastAPILimiter.init(redis_instance)