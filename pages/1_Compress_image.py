# pages/1_Compress_image.py
import streamlit as st
from pages_shared import apply_dark_theme, hide_multipage_header, upload_and_select_images
from utils.compression import compress_image_kmeans
from utils.common import pil_to_bytes, images_to_zip


def main():
    st.set_page_config(page_title="Compress Image", layout="wide")
    apply_dark_theme()
    hide_multipage_header()

    st.title("🗜️ Compress IMAGE")

    images, active_idx, active_img = upload_and_select_images("compress")
    if images is None:
        return

    k = st.slider("Number of colors (K)", 2, 64, 16)

    if st.button("Run compression"):
        with st.spinner("Compressing images..."):
            out_images = [compress_image_kmeans(img, k) for img in images]

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Before**")
            st.image(active_img, use_container_width=False)
        with col2:
            st.markdown(f"**After — K={k}**")
            st.image(out_images[active_idx], use_container_width=False)

        st.markdown("### Download")
        if len(out_images) == 1:
            st.download_button(
                "⬇️ Download compressed",
                data=pil_to_bytes(out_images[0], "PNG"),
                file_name="compressed.png",
            )
        else:
            zip_buffer = images_to_zip(
                out_images,
                file_prefix="compressed",
                format="PNG",
            )
            st.download_button(
                "⬇️ Download all as ZIP",
                data=zip_buffer,
                file_name="compressed_batch.zip",
            )


if __name__ == "__main__":
    main()
