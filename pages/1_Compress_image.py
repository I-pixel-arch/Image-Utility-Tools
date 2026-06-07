import streamlit as st
from pages_shared import apply_dark_theme, back_button, upload_and_select_images
from utils.compression import compress_image_kmeans
from utils.common import pil_to_bytes, images_to_zip


def main() -> None:
    st.set_page_config(page_title="Compress Image", layout="wide", page_icon="🗜️")
    apply_dark_theme()
    back_button()

    st.title("🗜️ Compress Image")
    st.caption("Reduces colour palette via K-Means quantisation — great for PNGs with flat colours.")

    images, active_idx, active_img = upload_and_select_images("compress")
    if images is None:
        return

    k = st.slider(
        "Number of colours (K)",
        min_value=2, max_value=64, value=16,
        help="Lower = smaller file, fewer colours. Higher = better quality, larger file.",
    )

    if st.button("🗜️ Run Compression", type="primary", use_container_width=True):
        out_images = []
        progress = st.progress(0, text="Compressing…")
        for i, img in enumerate(images):
            try:
                out_images.append(compress_image_kmeans(img, k))
            except Exception as e:
                st.error(f"Error on image {i + 1}: {e}")
                out_images.append(img)
            progress.progress((i + 1) / len(images), text=f"Compressed {i + 1}/{len(images)}")
        progress.empty()

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Before**")
            st.image(active_img, use_container_width=True)
        with col2:
            st.markdown(f"**After — {k} colours**")
            st.image(out_images[active_idx], use_container_width=True)

        st.markdown("### Download")
        if len(out_images) == 1:
            st.download_button(
                "⬇️ Download compressed",
                data=pil_to_bytes(out_images[0], "PNG"),
                file_name="compressed.png",
                mime="image/png",
            )
        else:
            st.download_button(
                "⬇️ Download all as ZIP",
                data=images_to_zip(out_images, "compressed", "PNG"),
                file_name="compressed_batch.zip",
                mime="application/zip",
            )


if __name__ == "__main__":
    main()
