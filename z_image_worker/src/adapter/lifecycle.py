import signal
import sys
import logging
import torch

logger = logging.getLogger("Lifecycle")

class LifecycleManager:
    def __init__(self):
        self.is_shutting_down = False
        # Register signals for Kubernetes/RunPod termination
        signal.signal(signal.SIGTERM, self._handle_exit)
        signal.signal(signal.SIGINT, self._handle_exit)

    def keep_gpu_warm(self):
        """
        OPTIMIZATION: Prevents GPU from entering power-save modes (P-states).
        Ensures consistent <2s latency even for infrequent requests.
        """
        if torch.cuda.is_available():
            # Minimal compute to keep clock speeds high
            torch.randn(1, device="cuda") @ torch.randn(1, device="cuda")

    def _handle_exit(self, signum, frame):
        logger.info(f"Received signal {signum}. Starting graceful shutdown...")
        self.is_shutting_down = True
        # Logic to wait for current job to finish could be added here

    def can_accept_job(self) -> bool:
        return not self.is_shutting_down

    def shutdown(self):
        """Cleanup resources."""
        import torch
        logger.info("Releasing GPU resources...")
        torch.cuda.empty_cache()
        sys.exit(0)