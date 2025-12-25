import datetime
from pydantic import BaseModel, HttpUrl, Field, validator
from typing import Optional, Literal
import re

class GenerationRequest(BaseModel):
    # Strict URL validation and character limits for prompts
    face_url: HttpUrl = Field(..., description="URL of the identity face image")
    pose_url: HttpUrl = Field(..., description="URL of the target pose/control image")
    prompt: str = Field(..., min_length=5, max_length=500, example="High-end fashion photography, studio lighting")
    outfit_prompt: str = Field(..., min_length=3, max_length=300, example="Red velvet tuxedo")
    
    # Determinism and Configuration
    seed: int = Field(default=42, ge=0, le=2147483647)
    target_part: Literal["upper", "lower", "full_body"] = "upper"
    priority: bool = Field(default=False, description="Internal flag for Pro-tier routing")

    @validator('prompt', 'outfit_prompt')
    def sanitize_prompts(cls, v):
        # Prevent prompt injection or malicious scripts
        sanitized = re.sub(r'[<>{}[\]\\]', '', v)
        return sanitized.strip()

class GenerationResponse(BaseModel):
    job_id: str
    status: str
    estimated_wait_time: int # In seconds


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    output_url: Optional[str] = None
    error: Optional[str] = None
    progress: int = 0  # 0 to 100 percentage
    created_at: datetime
    updated_at: datetime