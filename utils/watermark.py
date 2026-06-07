import cv2
import numpy as np
from PIL import Image

def inpaint_area(img_rgb: np.ndarray, mask: np.ndarray, radius: int = 3) -> np.ndarray:
    return cv2.inpaint(img_rgb, mask, radius, cv2.INPAINT_TELEA)

def remove_watermark_auto(image: Image.Image) -> Image.Image:
    img = np.array(image.convert("RGB"))
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    
    _, bright = cv2.threshold(gray, 245, 255, cv2.THRESH_BINARY)
    _, dark = cv2.threshold(gray, 10, 255, cv2.THRESH_BINARY_INV)
    
    mask = cv2.bitwise_or(edges, bright)
    mask = cv2.bitwise_or(mask, dark)
    
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.dilate(mask, kernel, iterations=2)
    
    result = inpaint_area(img, mask)
    return Image.fromarray(result)

def remove_watermark_with_roi(image: Image.Image, roi: tuple) -> Image.Image:
    img = np.array(image.convert("RGB"))
    full_mask = np.zeros(img.shape[:2], dtype=np.uint8)
    x, y, w, h = roi
    
    roi_img = img[y:y+h, x:x+w]
    gray_roi = cv2.cvtColor(roi_img, cv2.COLOR_RGB2GRAY)
    
    edges = cv2.Canny(gray_roi, 50, 150)
    _, bright = cv2.threshold(gray_roi, 200, 255, cv2.THRESH_BINARY)
    mask_roi = cv2.bitwise_or(edges, bright)
    
    kernel = np.ones((3, 3), np.uint8)
    mask_roi = cv2.dilate(mask_roi, kernel, iterations=2)
    full_mask[y:y+h, x:x+w] = mask_roi
    
    result = inpaint_area(img, full_mask)
    return Image.fromarray(result)

def remove_watermark_by_color(image: Image.Image, color_lower, color_upper) -> Image.Image:
    img = np.array(image.convert("RGB"))
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    mask = cv2.inRange(hsv, np.array(color_lower), np.array(color_upper))
    
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.dilate(mask, kernel, iterations=2)
    
    result = inpaint_area(img, mask)
    return Image.fromarray(result)