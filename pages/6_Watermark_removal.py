import streamlit as st
import numpy as np
from PIL import Image, ImageDraw

from utils.watermark import remove_watermark_auto, remove_watermark_with_roi
from utils.common import pil_to_bytes, images_to_zip
from pages_shared import apply_dark_theme, back_button, upload_and_select_images

try:
    from streamlit_image_coordinates import streamlit_image_coordinates
    _COORDS_OK = True
except ImportError:
    _COORDS_OK = False

def _draw_roi_overlay(img: Image.Image, roi: tuple[int, int, int, int]) -> Image.Image:
    x, y, w, h = roi
    preview = img.convert("RGBA")
    overlay = Image.new("RGBA", preview.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle([x, y, x + w, y + h], fill=(59, 130, 246, 60), outline=(59, 130, 246, 255), width=3)
    return Image.alpha_composite(preview, overlay)

def main() -> None:
    st.set_page_config(page_title="Watermark Removal", layout="wide", page_icon="🧼")
    apply_dark_theme()
    back_button()

    st.title("🧼 Remove Watermark")

    images, active_idx, active_img = upload_and_select_images("upload_watermark")
    if images is None:
        return

    st.sidebar.header("Settings")
    mode = st.sidebar.radio(
        "Removal Mode",
        ["Automatic", "Manual (Controls)", "Manual (Mouse ROI)"],
    )
    inpaint_radius = st.sidebar.slider(
        "Inpaint radius",
        min_value=1, max_value=15, value=5,
        help="Larger values fill bigger gaps more smoothly, but can blur detail.",
    )

    roi: tuple[int, int, int, int] | None = None
    preview_img = active_img.copy()

    if mode == "Manual (Controls)":
        st.sidebar.markdown("---")
        st.sidebar.markdown("### Define Watermark Area")
        img_w, img_h = active_img.size

        default_x = int(img_w * 0.7)
        default_y = int(img_h * 0.8)

        c1, c2 = st.sidebar.columns(2)
        x_val = c1.number_input("X", 0, img_w - 1, default_x, step=1)
        y_val = c2.number_input("Y", 0, img_h - 1, default_y, step=1)

        max_w = max(1, img_w - x_val)
        max_h = max(1, img_h - y_val)
        w_val = st.sidebar.slider("Width",  1, max_w, min(150, max_w))
        h_val = st.sidebar.slider("Height", 1, max_h, min(50,  max_h))

        roi = (x_val, y_val, w_val, h_val)
        preview_img = _draw_roi_overlay(active_img, roi)

    elif mode == "Manual (Mouse ROI)":
        if not _COORDS_OK:
            st.error(
                "`streamlit-image-coordinates` is not installed.\n\n"
                "Run: `pip install streamlit-image-coordinates`"
            )
        else:
            st.markdown("### Click twice to select the watermark area")
            st.caption("First click = top-left corner · Second click = bottom-right corner")

            for k in ("roi_pt1", "roi_pt2"):
                if k not in st.session_state:
                    st.session_state[k] = None

            reset_col, _ = st.columns([1, 4])
            with reset_col:
                if st.button("🔄 Reset selection"):
                    st.session_state.roi_pt1 = None
                    st.session_state.roi_pt2 = None
                    st.rerun()         

            coords = streamlit_image_coordinates(active_img.convert("RGB"), key="mouse_roi")

            if coords is not None:
                cx, cy = int(coords["x"]), int(coords["y"])
                if st.session_state.roi_pt1 is None:
                    st.session_state.roi_pt1 = (cx, cy)
                    st.info(f"Top-left set at ({cx}, {cy}). Now click the bottom-right corner.")
                elif st.session_state.roi_pt2 is None:
                    st.session_state.roi_pt2 = (cx, cy)
                    st.success(f"Bottom-right set at ({cx}, {cy}).")

            pt1, pt2 = st.session_state.roi_pt1, st.session_state.roi_pt2

            if pt1 and pt2:
                x = min(pt1[0], pt2[0])
                y = min(pt1[1], pt2[1])
                w = max(1, abs(pt2[0] - pt1[0]))
                h = max(1, abs(pt2[1] - pt1[1]))
                roi = (x, y, w, h)
                preview_img = _draw_roi_overlay(active_img, roi)
                st.sidebar.success(f"ROI: X={x} Y={y} W={w} H={h}")
            else:
                st.sidebar.info("Click twice on the image to define the region.")

    st.markdown("### Preview")
    st.image(preview_img, use_container_width=True)
    st.markdown("---")

    run_disabled = mode == "Manual (Mouse ROI)" and roi is None

    if st.button("✨ Clean Image", type="primary", use_container_width=True, disabled=run_disabled):
        out_images = []
        progress = st.progress(0, "Processing…")
        for i, img in enumerate(images):
            try:
                if mode == "Automatic":
                    result = remove_watermark_auto(img, radius=inpaint_radius)
                else:
                    result = remove_watermark_with_roi(img, roi, radius=inpaint_radius)
                out_images.append(result)
            except Exception as e:
                st.error(f"Error on image {i + 1}: {e}")
                out_images.append(img)
            progress.progress((i + 1) / len(images))
        progress.empty()

        st.success("Done!")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Original**")
            st.image(active_img, use_container_width=True)
        with col2:
            st.markdown("**Result**")
            st.image(out_images[active_idx], use_container_width=True)

        st.markdown("### Download")
        if len(out_images) == 1:
            st.download_button(
                "⬇️ Download cleaned image",
                pil_to_bytes(out_images[0]),
                file_name="watermark_removed.png",
                mime="image/png",
            )
        else:
            st.download_button(
                "⬇️ Download all as ZIP",
                images_to_zip(out_images, "watermark_removed", "PNG"),
                file_name="watermark_removed_batch.zip",
                mime="application/zip",
            )

if __name__ == "__main__":
    main()
