import numpy as np
from sklearn.cluster import KMeans, MiniBatchKMeans
from PIL import Image

_KMEANS_FIT_MAX_PX = 200_000


def compress_image_kmeans(img: Image.Image, k: int = 16) -> Image.Image:
    img_rgb = img.convert("RGB")
    img_np = np.array(img_rgb, dtype=np.uint8)
    h, w = img_np.shape[:2]
    total_px = h * w

    pixels_full = img_np.reshape(-1, 3).astype(np.float32)

    if total_px > _KMEANS_FIT_MAX_PX:
        scale = (_KMEANS_FIT_MAX_PX / total_px) ** 0.5
        small_w = max(1, int(w * scale))
        small_h = max(1, int(h * scale))
        small = img_rgb.resize((small_w, small_h), Image.Resampling.LANCZOS)
        fit_pixels = np.array(small).reshape(-1, 3).astype(np.float32)
    else:
        fit_pixels = pixels_full

    km = MiniBatchKMeans(
        n_clusters=k,
        n_init=3,
        random_state=42,
        batch_size=min(4096, len(fit_pixels)),
    )
    km.fit(fit_pixels)

    labels = km.predict(pixels_full)
    palette = km.cluster_centers_.clip(0, 255).astype(np.uint8)
    recoloured = palette[labels].reshape(h, w, 3)

    out = Image.fromarray(recoloured, mode="RGB")

    if img.mode == "RGBA":
        out = out.convert("RGBA")
        out.putalpha(img.split()[3])

    return out
