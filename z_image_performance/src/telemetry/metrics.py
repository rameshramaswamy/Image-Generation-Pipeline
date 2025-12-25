import time
from prometheus_client import Histogram, Counter, Gauge

# Metrics definitions
INFERENCE_TIME = Histogram('image_gen_latency_seconds', 'Time taken for full 7-stage pipeline')
VRAM_USAGE = Gauge('gpu_vram_usage_bytes', 'Current VRAM allocation')
STAGE_FAILS = Counter('pipeline_stage_failures_total', 'Failures per stage', ['stage_name'])

class TelemetryTracker:
    def __init__(self):
        self.start_time = None

    def start_inference(self):
        self.start_time = time.perf_counter()

    def end_inference(self):
        latency = time.perf_counter() - self.start_time
        INFERENCE_TIME.observe(latency)
        VRAM_USAGE.set(torch.cuda.memory_allocated())

    def log_stage_failure(self, stage: str):
        STAGE_FAILS.labels(stage_name=stage).inc()