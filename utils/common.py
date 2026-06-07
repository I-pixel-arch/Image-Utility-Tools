from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image


def pil_to_bytes(img: Image.Image, format: str = "PNG") -> bytes:
    buf = BytesIO()
    if format.upper() == "JPEG" and img.mode in ("RGBA", "LA", "P"):
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
        img = bg
    img.save(buf, format=format)
    return buf.getvalue()


def images_to_zip(
    images: list[Image.Image],
    file_prefix: str = "image",
    format: str = "PNG",
    ext: str | None = None,
) -> bytes:
    if ext is None:
        ext = format.lower()

    buf = BytesIO()
    with ZipFile(buf, "w", compression=ZIP_DEFLATED) as zf:
        for idx, img in enumerate(images, start=1):
            zf.writestr(
                f"{file_prefix}_{idx}.{ext}",
                pil_to_bytes(img, format=format),
            )
    return buf.getvalue()
