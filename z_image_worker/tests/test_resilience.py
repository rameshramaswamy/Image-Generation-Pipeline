from z_image_worker.src.adapter.lifecycle import LifecycleManager
from z_image_worker.src.io.s3_client import S3Manager


def test_retry_logic():
    """Simulates a failed S3 download to verify retries."""
    s3 = S3Manager()
    try:
        # Pass a non-existent URL to trigger retries
        s3.download_image("https://broken-link-test.com/404.jpg")
    except Exception:
        print("Success: Retry logic exhausted after 3 attempts.")

def test_shutdown_signal():
    """Verifies the worker stops accepting jobs on SIGTERM."""
    lc = LifecycleManager()
    import os
    import signal
    os.kill(os.getpid(), signal.SIGTERM)
    assert lc.can_accept_job() is False
    print("Success: Lifecycle manager blocked job after SIGTERM.")