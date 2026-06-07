import streamlit as st
from PIL import Image
from streamlit_cropper import st_cropper
from utils.common import pil_to_bytes, images_to_zip
from utils.crop_drag import crop_region
from pages_shared import apply_dark_theme, back_button, upload_and_select_images


_ASPECT_MAP: dict[str, tuple[int, int] | None] = {
    "Freeform":        None,
    "Square (1:1)":    (1, 1),
    "Portrait (4:5)":  (4, 5),
    "Landscape (16:9)":(16, 9),
    "Standard (4:3)":  (4, 3),
}


def main() -> None:
    st.set_page_config(page_title="Crop Image", layout="wide", page_icon="✂️")
    apply_dark_theme()
    back_button()

    st.title("✂️ Crop Image")

    images, active_idx, active_img = upload_and_select_images("upload_crop")
    if images is None:
        return

    st.sidebar.header("Crop Settings")

    aspect_choice = st.sidebar.selectbox("Aspect Ratio", list(_ASPECT_MAP.keys()))
    aspect_ratio = _ASPECT_MAP[aspect_choice]

    apply_mode = st.sidebar.radio(
        "Apply crop to:",
        ["Only active image", "All images"],
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 🖼️ Drag to Crop")
        crop_result = st_cropper(
            active_img,
            realtime_update=True,
            box_color="#3b82f6",
            aspect_ratio=aspect_ratio,
            key="cropper_ui",
        )
    with col2:
        st.markdown("### 🔍 Live Preview")
        if crop_result is not None:
            st.image(crop_result, use_container_width=True)

    st.markdown("---")

    cropper_state = st.session_state.get("cropper_ui") or {}
    bounds = cropper_state.get("bbox")

    if bounds:
        x1, y1, x2, y2 = (int(v) for v in bounds)
        w, h = max(1, x2 - x1), max(1, y2 - y1)
        st.sidebar.success(f"Crop region\nX: {x1}  Y: {y1}\nW: {w}  H: {h}")
    else:
        x1 = y1 = w = h = None
        st.sidebar.info("Drag a selection on the image.")

    if st.button("✨ Apply Crop", type="primary", use_container_width=True, disabled=bounds is None):
        if bounds is None:
            st.error("No crop area selected.")
            return

        with st.spinner("Cropping…"):
            if apply_mode == "Only active image":
                out_images = [crop_region(active_img, x1, y1, w, h)]
                preview_idx = 0         
            else:
                out_images = [crop_region(img, x1, y1, w, h) for img in images]
                preview_idx = active_idx

        st.success("Crop applied!")
        st.markdown("### Output")
        st.image(out_images[preview_idx], use_container_width=True)

        if len(out_images) == 1:
            st.download_button(
                "⬇️ Download Cropped Image",
                pil_to_bytes(out_images[0]),
                file_name="cropped.png",
                mime="image/png",
            )
        else:
            st.download_button(
                "⬇️ Download All as ZIP",
                images_to_zip(out_images, "cropped", "PNG"),
                file_name="cropped_batch.zip",
                mime="application/zip",
            )


if __name__ == "__main__":
    main()
