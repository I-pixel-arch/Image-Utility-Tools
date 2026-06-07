import os
from zipfile import ZipFile
from io import BytesIO

def batch_zip(images: list, result_images: list, output_name="batch_output.zip"):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as zipf:
        for idx, img in enumerate(result_images):
            img_bytes = BytesIO()
            img.save(img_bytes, format="PNG")
            zipf.writestr(f"processed_{idx}.png", img_bytes.getvalue())
    buffer.seek(0)
    return buffer
