import torch

class EmbeddingCache:
    def __init__(self):
        self._cache = {}

    def get_id_embedding(self, image_hash):
        return self._cache.get(f"id_{image_hash}")

    def set_id_embedding(self, image_hash, embedding):
        self._cache[f"id_{image_hash}"] = embedding
        
# Usage in IdentityReinforcer:
# If hash exists, pass 'id_embeds' directly to pipe instead of the raw image.