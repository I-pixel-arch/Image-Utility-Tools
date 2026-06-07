import streamlit as st
from PIL import Image
from streamlit_cropper import st_cropper
from utils.common import pil_to_bytes, images_to_zip
from utils.crop_drag import crop_region
from pages_shared import apply_dark_theme, hide_multipage_header, upload_and_select_images


def main():
    st.set_page_config(page_title="Crop Image", layout="wide")
    apply_dark_theme()
    hide_multipage_header()

    st.title("✂️ Crop IMAGE")

    images, active_idx, active_img = upload_and_select_images("upload_crop")
    if images is None:
        return

    st.sidebar.header("Crop Settings")

    aspect_choice = st.sidebar.selectbox(
        "Aspect Ratio",
        [
            "Freeform",
            "Square (1:1)",
            "Portrait (4:5)",
            "Landscape (16:9)",
        ],
        index=0,
    )

    if aspect_choice == "Freeform":
        aspect_ratio = None
    elif aspect_choice == "Square (1:1)":
        aspect_ratio = (1, 1)
    elif aspect_choice == "Portrait (4:5)":
        aspect_ratio = (4, 5)
    elif aspect_choice == "Landscape (16:9)":
        aspect_ratio = (16, 9)

    apply_mode = st.sidebar.radio(
        "Apply crop to:",
        ["Only active image", "All images"],
        index=0,
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### 🖼️ Original (Drag to Crop)")
        crop_result = st_cropper(
            active_img,
            realtime_update=True,
            box_color="#FF0000",
            aspect_ratio=aspect_ratio,
            key="cropper_ui"
        )

    with col2:
        st.markdown("### 🔍 Live Crop Preview")
        st.image(crop_result, use_container_width=False)

    st.markdown("---")

    cropper_state = st.session_state.get("cropper_ui", {})
    bounds = cropper_state.get("bbox", None)

    if bounds:
        x1, y1, x2, y2 = bounds
        w = max(1, x2 - x1)
        h = max(1, y2 - y1)

        st.sidebar.success(f"Crop Box:\nX:{x1}, Y:{y1}\nW:{w}, H:{h}")
    else:
        x1 = y1 = w = h = None
        st.sidebar.warning("Drag on the image to select a region.")

    if st.button("✨ Apply Crop", type="primary", use_container_width=True):

        if bounds is None:
            st.error("No crop area selected!")
            return

        with st.spinner("Cropping images..."):

            if apply_mode == "Only active image":
                out_images = [crop_region(active_img, x1, y1, w, h)]
            else:
                out_images = [
                    crop_region(img, x1, y1, w, h)
                    for img in images
                ]

        st.success("Crop Applied!")
        st.markdown("### Final Output")
        st.image(out_images[active_idx], use_container_width=True)

        if len(out_images) == 1:
            st.download_button(
                "⬇️ Download Cropped Image",
                pil_to_bytes(out_images[0]),
                file_name="cropped.png",
                mime="image/png"
            )
        else:
            zip_bytes = images_to_zip(out_images, "cropped", "PNG")
            st.download_button(
                "⬇️ Download All as ZIP",
                zip_bytes,
                file_name="cropped_batch.zip",
                mime="application/zip"
            )

if __name__ == "__main__":
    main()