from PIL import Image

def convert_format(img: Image, format_type="JPEG"):
    rgb = img.convert("RGB") 
    return rgb, format_type.lower()