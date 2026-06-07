# utils/common.py
from io import BytesIO
from zipfile import ZipFile
from PIL import Image


def pil_to_bytes(img: Image.Image, format: str = "PNG") -> bytes:
    buf = BytesIO()
    img.save(buf, format=format)
    return buf.getvalue()


def images_to_zip(
    images,
    file_prefix: str = "image",
    format: str = "PNG",
    ext: str | None = None,
) -> BytesIO:
    if ext is None:
        ext = format.lower()

    mem = BytesIO()
    with ZipFile(mem, "w") as zf:
        for idx, img in enumerate(images, start=1):
            zf.writestr(
                f"{file_prefix}_{idx}.{ext}",
                pil_to_bytes(img, format=format),
            )
    mem.seek(0)
    return mem
