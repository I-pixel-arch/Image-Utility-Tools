import numpy as np
from sklearn.cluster import KMeans
from PIL import Image

def compress_image_kmeans(img: Image.Image, k: int = 16) -> Image.Image:
    img_rgb = img.convert("RGB")
    img_np = np.array(img_rgb)

    h, w, c = img_np.shape 
    img_reshaped = img_np.reshape(-1, 3)

    kmeans = KMeans(n_clusters=k, random_state=0)
    labels = kmeans.fit_predict(img_reshaped)
    palette = kmeans.cluster_centers_.astype("uint8")

    compressed = palette[labels].reshape(h, w, 3)

    out_img = Image.fromarray(compressed, mode="RGB")

    if img.mode == "RGBA":
        alpha = np.array(img.split()[-1])
        out_img.putalpha(Image.fromarray(alpha))

    return out_img
