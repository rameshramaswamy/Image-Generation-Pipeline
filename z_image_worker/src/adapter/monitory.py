import torch
import psutil
import os

class HealthMonitor:
    def __init__(self, vram_threshold_gb: int = 2):
        self.vram_threshold_gb = vram_threshold_gb

    def check_gpu_health(self) -> dict:
        """Returns GPU metrics and health status."""
        if not torch.cuda.is_available():
            return {"status": "unhealthy", "reason": "no_gpu"}
        
        free_vram = torch.cuda.mem_get_info()[0] / 1024**3 # Convert to GB
        
        status = "healthy"
        if free_vram < self.vram_threshold_gb:
            status = "degraded" # Warning state: close to OOM
            
        return {
            "status": status,
            "free_vram_gb": round(free_vram, 2),
            "cpu_usage": psutil.cpu_percent(),
            "pid": os.getpid()
        }