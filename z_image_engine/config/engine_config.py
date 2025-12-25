from pydantic import BaseModel, Field
from typing import Dict, List

class StageConfig(BaseModel):
    ip_scale: float
    denoising_strength: float = 0.0
    steps: int = 4

class EngineSettings(BaseModel):
    model_id: str = "tongyi-mai/Z-Image-Turbo"
    device: str = "cuda"
    vram_limit_gb: int = 16
    
    # 7-Stage Hyperparameters
    stages: Dict[str, StageConfig] = {
        "anchoring": StageConfig(ip_scale=0.85, steps=4),
        "refinement": StageConfig(ip_scale=0.5, denoising_strength=0.35, steps=4),
        "inpainting": StageConfig(ip_scale=0.2, denoising_strength=0.8, steps=4),
        "final_lock": StageConfig(ip_scale=0.9, denoising_strength=0.15, steps=4)
    }