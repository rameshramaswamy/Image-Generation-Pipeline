class ZImageEngine:
    def __init__(self, model_manager, settings: EngineSettings):
        self.mm = model_manager
        self.settings = settings
        self.pipe = self.mm.load_z_image_turbo(settings.model_id)
        self.segmentor = SCHPSegmentor(device=settings.device)
        self.identity = IdentityReinforcer(self.pipe)

    @torch.inference_mode()
    def generate(self, params: dict) -> Image.Image:
        generator = self._get_generator(params.get("seed", 42))
        ref_id = params["face_image"]
        
        # ASYNC OPTIMIZATION: Prepare identity features while pipeline warms up
        # (Handled internally by load_ip_adapter)
        
        # 1-3. BASE (Optimized with ControlNet End-Scheduling)
        self.identity.set_scale(self.settings.stages["anchoring"].ip_scale)
        latents = self.pipe(
            prompt=params["prompt"],
            image=params["pose_image"],
            output_type="latent",
            ip_adapter_image=ref_id,
            num_inference_steps=4,
            control_guidance_end=0.5, 
            generator=generator
        ).images[0]

        # 4. REFINEMENT
        refined_img = self.pipe.img2img(
            prompt=params["prompt"],
            image=latents,
            strength=0.3,
            generator=generator
        ).images[0]

        # 5. MASKING (With Morphological Refinement)
        raw_mask = self.segmentor.get_clothing_mask(refined_img)
        refined_mask = self.segmentor.refine_mask(raw_mask)

        # 6. INPAINTING (Optimized Denoising)
        self.identity.set_scale(self.settings.stages["inpainting"].ip_scale)
        outfit_img = self.pipe.inpaint(
            prompt=params["outfit_prompt"],
            image=refined_img,
            mask_image=refined_mask,
            strength=0.75,
            generator=generator
        ).images[0]

        # 7. FINAL IDENTITY LOCK
        return self.identity.apply_face_lock(outfit_img, ref_id, generator, strength=0.1, scale=0.9)
    
    def prepare_image(image: Image.Image):
        """OPTIMIZATION: Convert to Pinned Memory for faster GPU transfer."""
        tensor = transforms.ToTensor()(image)
        return tensor.pin_memory() # Faster transfer to CUDA later