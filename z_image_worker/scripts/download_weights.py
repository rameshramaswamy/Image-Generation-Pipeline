import torch
from diffusers import StableDiffusionXLInpaintPipeline
import os

def download():
    model_id = "tongyi-mai/Z-Image-Turbo"
    print(f"Baking weights for {model_id}...")
    
    # Pre-download all components
    StableDiffusionXLInpaintPipeline.from_pretrained(
        model_id, 
        torch_dtype=torch.float16,
        use_safetensors=True
    )
    # Add ControlNet and IP-Adapter weights here
    print("Weights successfully cached in /root/.cache/huggingface")

if __name__ == "__main__":
    download()