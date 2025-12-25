import torch
from PIL import Image

class IdentityReinforcer:
    def __init__(self, pipe):
        self.pipe = pipe

    def set_scale(self, scale: float):
        """Standardized interface for IP-Adapter scaling."""
        self.pipe.set_ip_adapter_scale(scale)

    def apply_face_lock(self, image: Image.Image, ref_image: Image.Image, generator, strength: float, scale: float):
        self.set_scale(scale)
        # Using a specialized prompt for facial detail to trigger the IP-Adapter's high-freq response
        return self.pipe.img2img(
            prompt="photorealistic portrait, highly detailed facial features",
            image=image,
            ip_adapter_image=ref_image,
            strength=strength,
            num_inference_steps=4,
            generator=generator
        ).images[0]