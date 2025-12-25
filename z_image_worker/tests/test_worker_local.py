from z_image_worker.src.adapter.runpod_handler import WorkerHandler

def test_local_worker_loop():
    handler = WorkerHandler()
    mock_job = {
        "input": {
            "prompt": "Professional headshot",
            "outfit_prompt": "Grey blazer",
            "face_url": "https://example.com/my_face.jpg",
            "pose_url": "https://example.com/pose_ref.jpg",
            "seed": 42
        }
    }
    
    result = handler.job_handler(mock_job)
    print(f"Worker Result: {result}")

if __name__ == "__main__":
    test_local_worker_loop()