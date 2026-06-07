import streamlit as st
import numpy as np
from PIL import Image, ImageDraw

from utils.watermark import remove_watermark_auto, remove_watermark_with_roi
from utils.common import pil_to_bytes, images_to_zip
from pages_shared import apply_dark_theme, hide_multipage_header, upload_and_select_images

# Mouse-based ROI selection
try:
    from streamlit_image_coordinates import streamlit_image_coordinates
    COORDS_AVAILABLE = True
except ImportError:
    COORDS_AVAILABLE = False


def main():
    st.set_page_config(page_title="Watermark Removal", layout="wide")
    apply_dark_theme()
    hide_multipage_header()

    st.title("🧼 Remove Watermark")

    images, active_idx, active_img = upload_and_select_images("upload_watermark")
    if images is None:
        return

    # --- Sidebar Controls ---
    st.sidebar.header("Settings")
    mode = st.sidebar.radio(
        "Removal Mode",
        ["Automatic", "Manual (Controls)", "Manual (Mouse ROI)"]
    )

    roi = None
    preview_img = active_img.copy()

    # =========================
    #  Manual (Controls) Mode
    # =========================
    if mode == "Manual (Controls)":
        st.sidebar.markdown("---")
        st.sidebar.write("### Define Watermark Area (Sliders)")
        st.sidebar.info("Use the controls below to cover the watermark with the red box.")

        w_img, h_img = active_img.size

        # Default top-left (bottom-right area)
        default_x = int(w_img * 0.7)
        default_y = int(h_img * 0.8)

        st.sidebar.markdown("**Position (Top-Left)**")
        col1, col2 = st.sidebar.columns(2)

        with col1:
            x_val = st.number_input(
                "X (px)",
                min_value=0,
                max_value=w_img - 1,
                value=default_x,
                step=1
            )
        with col2:
            y_val = st.number_input(
                "Y (px)",
                min_value=0,
                max_value=h_img - 1,
                value=default_y,
                step=1
            )

        st.sidebar.markdown("**Region Size**")

        max_w_available = max(1, w_img - x_val)
        max_h_available = max(1, h_img - y_val)

        safe_w = min(150, max_w_available)
        safe_h = min(50, max_h_available)

        w_val = st.sidebar.slider(
            "Width",
            min_value=1,
            max_value=max_w_available,
            value=safe_w
        )

        h_val = st.sidebar.slider(
            "Height",
            min_value=1,
            max_value=max_h_available,
            value=safe_h
        )

        roi = (x_val, y_val, w_val, h_val)

        # Draw semi-transparent overlay for preview
        preview_img = preview_img.convert("RGBA")
        overlay = Image.new("RGBA", preview_img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        draw.rectangle(
            [x_val, y_val, x_val + w_val, y_val + h_val],
            fill=(255, 0, 0, 80),
            outline=(255, 0, 0, 255),
            width=3
        )

        preview_img = Image.alpha_composite(preview_img, overlay)

    # =========================
    #  Manual (Mouse ROI) Mode
    # =========================
    elif mode == "Manual (Mouse ROI)":
        if not COORDS_AVAILABLE:
            st.sidebar.error("⚠️ `streamlit-image-coordinates` is not installed.")
            st.sidebar.code("pip install streamlit-image-coordinates")
        else:
            st.markdown("### Click twice to define the watermark area")
            st.caption("First click = top-left corner, second click = bottom-right corner. Click again to reset.")

            # Init session state points
            if "roi_pt1" not in st.session_state:
                st.session_state.roi_pt1 = None
            if "roi_pt2" not in st.session_state:
                st.session_state.roi_pt2 = None

            # Show interactive image for coordinate picking
            coords = streamlit_image_coordinates(
                active_img.convert("RGB"),
                key="mouse_roi"
            )

            # Handle reset button
            if st.button("🔄 Reset selection (mouse ROI)"):
                st.session_state.roi_pt1 = None
                st.session_state.roi_pt2 = None
                coords = None  # ignore this click

            # Process clicks
            if coords is not None:
                x_click, y_click = coords["x"], coords["y"]

                if st.session_state.roi_pt1 is None:
                    st.session_state.roi_pt1 = (x_click, y_click)
                    st.info(f"Top-left set at: ({x_click}, {y_click}). Now click bottom-right.")
                else:
                    st.session_state.roi_pt2 = (x_click, y_click)
                    st.success(f"Bottom-right set at: ({x_click}, {y_click}).")

            pt1 = st.session_state.roi_pt1
            pt2 = st.session_state.roi_pt2

            if pt1 is not None and pt2 is not None:
                x1, y1 = pt1
                x2, y2 = pt2

                # Normalize to top-left / bottom-right
                x = int(min(x1, x2))
                y = int(min(y1, y2))
                w = int(abs(x2 - x1))
                h = int(abs(y2 - y1))

                # Avoid zero-size
                w = max(1, w)
                h = max(1, h)

                roi = (x, y, w, h)

                # Draw overlay preview
                preview_img = preview_img.convert("RGBA")
                overlay = Image.new("RGBA", preview_img.size, (0, 0, 0, 0))
                draw = ImageDraw.Draw(overlay)
                draw.rectangle(
                    [x, y, x + w, y + h],
                    fill=(255, 0, 0, 80),
                    outline=(255, 0, 0, 255),
                    width=3,
                )
                preview_img = Image.alpha_composite(preview_img, overlay)

                st.sidebar.success(f"ROI Selected:\nX={x}, Y={y}, W={w}, H={h}")
            else:
                st.sidebar.info("Click twice on the image to define the region (top-left then bottom-right).")

    st.markdown("### Selected Image")
    st.image(preview_img, caption="Active Image", width=700)

    st.markdown("---")
    disable_run = (mode == "Manual (Mouse ROI)" and roi is None)

    if st.button("✨ Clean Image", type="primary", use_container_width=True, disabled=disable_run):
        with st.spinner("Processing..."):
            out_images = []

            for img in images:
                try:
                    if mode == "Automatic":
                        res = remove_watermark_auto(img)
                    else:
                        res = remove_watermark_with_roi(img, roi)
                    out_images.append(res)
                except Exception as e:
                    st.error(f"Error processing image: {e}")
                    out_images.append(img)  

            st.success("Processing Complete!")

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
                    mime="image/png"
                )
            else:
                zip_bytes = images_to_zip(
                    out_images,
                    file_prefix="watermark_removed",
                    format="PNG",
                )
                st.download_button(
                    "⬇️ Download all as ZIP",
                    zip_bytes,
                    file_name="watermark_removed_batch.zip",
                    mime="application/zip"
                )

if __name__ == "__main__":
    main()