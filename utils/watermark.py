from __future__ import annotations

import cv2
import numpy as np
from PIL import Image


def _to_rgb(image: Image.Image) -> np.ndarray:
    return np.array(image.convert("RGB"), dtype=np.uint8)


def _inpaint(img_rgb: np.ndarray, mask: np.ndarray, radius: int = 5) -> np.ndarray:
    return cv2.inpaint(img_rgb, mask, radius, cv2.INPAINT_TELEA)


def _build_overlay_mask(gray: np.ndarray) -> np.ndarray:
    edges = cv2.Canny(gray, 80, 180)

    blurred = cv2.GaussianBlur(gray, (15, 15), 0)
    diff = cv2.absdiff(gray, blurred)
    _, high_contrast = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)

    mask = cv2.bitwise_or(edges, high_contrast)

    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.dilate(mask, kernel, iterations=2)
    return mask


def _clip_roi(x: int, y: int, w: int, h: int, img_h: int, img_w: int) -> tuple[int, int, int, int]:
    x = max(0, min(x, img_w - 1))
    y = max(0, min(y, img_h - 1))
    w = max(1, min(w, img_w - x))
    h = max(1, min(h, img_h - y))
    return x, y, w, h

def remove_watermark_auto(image: Image.Image, radius: int = 5) -> Image.Image:
    img = _to_rgb(image)
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    mask = _build_overlay_mask(gray)
    result = _inpaint(img, mask, radius)
    return Image.fromarray(result)


def remove_watermark_with_roi(
    image: Image.Image,
    roi: tuple[int, int, int, int],
    radius: int = 5,
) -> Image.Image:
    img = _to_rgb(image)
    img_h, img_w = img.shape[:2]

    x, y, w, h = _clip_roi(*roi, img_h, img_w)

    full_mask = np.zeros((img_h, img_w), dtype=np.uint8)
    roi_patch = img[y: y + h, x: x + w]

    gray_roi = cv2.cvtColor(roi_patch, cv2.COLOR_RGB2GRAY)
    roi_mask = _build_overlay_mask(gray_roi)

    coverage = roi_mask.sum() / (roi_mask.size * 255)
    if coverage < 0.02:
        roi_mask = np.full_like(roi_mask, 255)

    full_mask[y: y + h, x: x + w] = roi_mask
    result = _inpaint(img, full_mask, radius)
    return Image.fromarray(result)


def remove_watermark_by_color(
    image: Image.Image,
    color_lower: tuple[int, int, int],
    color_upper: tuple[int, int, int],
    radius: int = 5,
) -> Image.Image:
    img = _to_rgb(image)
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    mask = cv2.inRange(hsv, np.array(color_lower, dtype=np.uint8),
                       np.array(color_upper, dtype=np.uint8))
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.dilate(mask, kernel, iterations=2)
    result = _inpaint(img, mask, radius)
    return Image.fromarray(result)
