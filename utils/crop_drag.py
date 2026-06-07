from PIL import Image

def crop_region(img: Image, left, top, width, height):
    right = left + width
    bottom = top + height
    return img.crop((left, top, right, bottom))
