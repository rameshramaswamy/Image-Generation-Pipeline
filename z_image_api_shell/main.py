from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.v1.generate import router as gen_router
from src.core.limiter import init_limiter

app = FastAPI(title="Z-Image Enterprise API", version="1.0.0")

# Security: CORS Policy
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourplatform.com"], # Strict origin
    allow_methods=["POST", "GET"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.on_event("startup")
async def startup():
    await init_limiter()

app.include_router(gen_router)

@app.get("/health")
async def health():
    return {"status": "operational", "version": "1.0.0"}