import numpy as np

def verify_determinism(img1: Image.Image, img2: Image.Image, threshold=0.01):
    """Checks if two images are mathematically identical within a small noise threshold."""
    arr1 = np.array(img1).astype(np.float32)
    arr2 = np.array(img2).astype(np.float32)
    
    mse = np.mean((arr1 - arr2) ** 2)
    if mse <= threshold:
        print(f"✅ Determinism Verified (MSE: {mse:.4f})")
    else:
        print(f"❌ Determinism Failed (MSE: {mse:.4f})")