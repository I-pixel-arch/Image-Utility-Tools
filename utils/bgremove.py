from rembg import remove, new_session
from PIL import Image
from io import BytesIO

session = new_session(model_name="u2net")

def remove_background(img: Image.Image) -> Image.Image:
    img_bytes = BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes = img_bytes.getvalue()

    output = remove(img_bytes, session=session)
    return Image.open(BytesIO(output)).convert("RGBA")
