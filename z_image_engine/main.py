import torch
from src.models.loader import ModelManager
from src.pipeline.orchestrator import ZImageEngine
from PIL import Image

def profile_vram(stage_name):
    allocated = torch.cuda.memory_allocated() / 1024**3
    reserved = torch.cuda.memory_reserved() / 1024**3
    print(f"[{stage_name}] VRAM Allocated: {allocated:.2f}GB | Reserved: {reserved:.2f}GB")
    
def run_testbed():
    # Setup
    mm = ModelManager()
    engine = ZImageEngine(mm)

    # Test inputs
    params = {
        "prompt": "A professional woman in a studio, highly detailed, 8k",
        "outfit_prompt": "A blue silk business suit",
        "face_image": Image.new("RGB", (512, 512), (255, 0, 0)), # Placeholder
        "pose_image": Image.new("RGB", (512, 512), (0, 255, 0)), # Placeholder
        "seed": 12345
    }

    # Determinism Check (Run twice)
    print("Testing Determinism...")
    out1 = engine.generate(params)
    out2 = engine.generate(params)
    
    # Simple Pixel Diff Check
    diff = np.sum(np.array(out1) - np.array(out2))
    print(f"Determinism Check: {'PASSED' if diff == 0 else 'FAILED'}")
    
    out1.save("assets/outputs/result_final.png")

if __name__ == "__main__":
    run_testbed()