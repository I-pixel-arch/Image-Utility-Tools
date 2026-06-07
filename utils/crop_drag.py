from PIL import Image


def crop_region(
    img: Image.Image,
    left: int,
    top: int,
    width: int,
    height: int,
) -> Image.Image:
    img_w, img_h = img.size

    left   = max(0, min(int(left),  img_w - 1))
    top    = max(0, min(int(top),   img_h - 1))
    right  = min(left + max(1, int(width)),  img_w)
    bottom = min(top  + max(1, int(height)), img_h)

    return img.crop((left, top, right, bottom))
