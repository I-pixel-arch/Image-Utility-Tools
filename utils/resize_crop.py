from PIL import Image

def resize_image(
    img: Image.Image,
    percent: int | None = None,
    width: int | None = None,
    height: int | None = None,
) -> Image.Image: 
    if percent is not None:
        new_w = max(1, int(img.width * percent / 100))
        new_h = max(1, int(img.height * percent / 100))
    elif width is not None and height is not None:
        new_w = max(1, int(width))
        new_h = max(1, int(height))
    else:
        raise ValueError("Provide either `percent` or both `width` and `height`.")

    return img.resize((new_w, new_h), Image.Resampling.LANCZOS)


def crop_image(
    img: Image.Image,
    left: int,
    top: int,
    right: int,
    bottom: int,
) -> Image.Image:
    return img.crop((left, top, right, bottom))
