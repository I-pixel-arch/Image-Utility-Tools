from PIL import Image


def convert_format(
    img: Image.Image,
    format_type: str = "JPEG",
) -> tuple[Image.Image, str, str | None]:
    fmt = format_type.upper()
    warning: str | None = None

    if fmt == "JPEG" and img.mode in ("RGBA", "LA", "P"):
        warning = (
            "⚠️ JPEG does not support transparency. "
            "The alpha channel has been composited onto a white background."
        )
        background = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "RGBA":
            background.paste(img, mask=img.split()[3])
        else:
            background.paste(img.convert("RGBA"), mask=img.convert("RGBA").split()[3])
        img = background
    else:
        img = img.convert("RGB") if fmt == "JPEG" else img

    return img, fmt.lower(), warning
