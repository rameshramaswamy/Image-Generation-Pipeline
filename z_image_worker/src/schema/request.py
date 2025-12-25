from pydantic import BaseModel, HttpUrl, Field, validator
from typing import Optional, Literal

class InferenceRequest(BaseModel):
    face_url: HttpUrl
    pose_url: HttpUrl
    prompt: str = Field(..., min_length=1, max_length=500)
    outfit_prompt: str = Field(..., min_length=1, max_length=500)
    seed: int = Field(default=42, ge=0)
    target_part: Literal["upper", "lower", "full_body"] = "upper"
    webhook_url: Optional[HttpUrl] = None # For Phase 3 async notifications

    @validator('prompt', 'outfit_prompt')
    def prevent_injection(cls, v):
        # Basic sanitization for production safety
        if "--" in v or ";" in v:
            raise ValueError("Potential injection characters detected")
        return v