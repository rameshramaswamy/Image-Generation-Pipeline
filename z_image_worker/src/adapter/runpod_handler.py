import base64
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import threading
import runpod
import torch
# We import the engine we built in Phase 1
from z_image_engine.src.pipeline.orchestrator import ZImageEngine
from z_image_engine.src.models.loader import ModelManager
from z_image_engine.config.engine_config import EngineSettings
from ..io.s3_client import S3Manager
import runpod
from .monitor import HealthMonitor
from .lifecycle import LifecycleManager

def background_upload(s3_manager, image, result_container):
    url = s3_manager.upload_image(image)
    result_container['url'] = url

class HardenedWorker:
    def __init__(self):
        self.monitor = HealthMonitor()
        self.lifecycle = LifecycleManager()
        self.s3 = S3Manager()
        
        # Phase 1 Engine Initialization
        try:
            self.settings = EngineSettings()
            self.mm = ModelManager()
            self.engine = ZImageEngine(self.mm, self.settings)
            logger.info("Worker Engine Initialized Successfully")
        except Exception as e:
            logger.critical(f"Engine Failed to Start: {e}")
            sys.exit(1)

    def _fetch_all_assets(self, job_input):
        """OPTIMIZATION: Concurrent downloads to eliminate sequential network wait."""
        with ThreadPoolExecutor(max_workers=2) as executor:
            face_future = executor.submit(self.s3.download_image, job_input["face_url"])
            pose_future = executor.submit(self.s3.download_image, job_input["pose_url"])
            
            return face_future.result(), pose_future.result()

    def handler(self, job):
        # 1. Check if worker is shutting down
        if not self.lifecycle.can_accept_job():
            return {"error": "worker_shutting_down", "retry": True}

        # 2. Monitor health before starting
        health = self.monitor.check_gpu_health()
        if health["status"] == "unhealthy":
            return {"error": "gpu_unhealthy", "details": health}

        # 3. Process Job with Telemetry
        try:
            job_input = job["input"]
            # Asset I/O (Retries handled internally by S3Manager)
            face, pose = self._fetch_all_assets(job["input"])
            
            # Inference (Phase 1 hardened logic)
            result_img = self.engine.generate({**job_input, "face_image": face, "pose_image": pose})
            
            preview_buffer = BytesIO()
            result_img.save(preview_buffer, format="WEBP", quality=20, optimize=True)
            base64_preview = base64.b64encode(preview_buffer.getvalue()).decode()

            # 3. OPTIMIZATION: Non-blocking S3 Upload
            res = {}
            upload_thread = threading.Thread(target=background_upload, args=(self.s3, result_img, res))
            upload_thread.start()
            
            return {
                "preview": f"data:image/webp;base64,{base64_preview}",
                "job_id": job["id"],
                "status": "processing_upload" 
            }
            
        except Exception as e:
            logger.error(f"Job Failed: {str(e)}")
            return {"status": "error", "message": str(e)}
        finally:
            # Aggressive VRAM cleanup after every job to prevent fragmentation
            self.mm.flush_memory()

# Entrypoint
if __name__ == "__main__":
    worker = HardenedWorker()
    runpod.serverless.start({"handler": worker.handler})