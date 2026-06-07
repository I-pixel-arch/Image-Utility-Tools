from PIL import Image

def resize_image(img, percent=None, width=None, height=None):
    if percent:
        width = int(img.width * percent / 100)
        height = int(img.height * percent / 100)

    return img.resize((width, height), Image.Resampling.LANCZOS)


def crop_image(img, left, top, right, bottom):
    return img.crop((left, top, right, bottom))
