from streamlit_cropper import st_cropper
from PIL import Image

def crop_selector(image: Image, box_color="#FF0000"):
    cropped = st_cropper(
        image,
        box_color=box_color,
        aspect_ratio=None,
        realtime_update=True,
    )

    return cropped
