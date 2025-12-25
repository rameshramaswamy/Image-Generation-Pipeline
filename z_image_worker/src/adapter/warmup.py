import torch
from PIL import Image

def capture_cuda_graph(engine, sample_input):
    """
    OPTIMIZATION: Capture the 4-step Turbo pass into a Static CUDA Graph.
    This eliminates the Python/CPU overhead during the main inference loop.
    """
    logger.info("Capturing CUDA Graph for Turbo Pass...")
    
    # Warmup for the allocator
    s = torch.cuda.Stream()
    s.wait_stream(torch.cuda.current_stream())
    with torch.cuda.stream(s):
        for _ in range(3):
            engine.pipe(**sample_input)
    torch.cuda.current_stream().wait_stream(s)

    # Capture
    g = torch.cuda.CUDAGraph()
    with torch.cuda.graph(g):
        static_output = engine.pipe(**sample_input)
    
    engine.cuda_graph = g
    engine.static_output = static_output
    logger.info("CUDA Graph Capture Complete.")
    
def run_warmup(engine):
    """Executes a micro-inference to compile CUDA kernels and warm VRAM."""
    logger.info("Starting Engine Warmup (JIT Compilation)...")
    dummy_img = Image.new('RGB', (512, 512), color='white')
    try:
        engine.generate({
            "prompt": "warmup",
            "outfit_prompt": "warmup",
            "face_image": dummy_img,
            "pose_image": dummy_img,
            "seed": 1
        })
        logger.info("Warmup Complete. CUDA Kernels Cached.")
    except Exception as e:
        logger.warning(f"Warmup failed: {e}. Performance may be degraded on first request.")