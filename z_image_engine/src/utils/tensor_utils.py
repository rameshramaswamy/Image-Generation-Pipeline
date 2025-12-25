import torch

def prepare_mask_tensor(mask_pil, device="cuda"):
    """
    OPTIMIZATION 4: Fast tensor conversion avoiding unnecessary CPU roundtrips.
    """
    mask = torch.from_numpy(np.array(mask_pil)).to(device).float() / 255.0
    return mask.unsqueeze(0).unsqueeze(0) # [1, 1, H, W]