import torch

class MemoryArchitect:
    @staticmethod
    def harden_vram_limit(pipe):
        """
        Prevents OOM during the 7-stage process.
        """
        # Enable VAE tiling for high-res reconstruction
        pipe.vae.enable_tiling()
        pipe.vae.enable_slicing()
        
        # Model offloading: Keeps only the active model (ControlNet/Transformer/VAE) in VRAM
        # Essential for 16GB workers (L4 / 4060 Ti)
        pipe.enable_sequential_cpu_offload()
        
        return pipe

    @staticmethod
    def flush():
        """Aggressive GPU garbage collection."""
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()