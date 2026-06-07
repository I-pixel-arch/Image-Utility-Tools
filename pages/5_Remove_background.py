import streamlit as st
from utils.bgremove import remove_background
from utils.common import pil_to_bytes, images_to_zip
from pages_shared import apply_dark_theme, back_button, upload_and_select_images


def main() -> None:
    st.set_page_config(page_title="Remove Background", layout="wide", page_icon="🎭")
    apply_dark_theme()
    back_button()

    st.title("🎭 Remove Background")
    st.caption("Powered by U²-Net. Works best on subjects with a clear foreground (people, objects, products).")

    images, active_idx, active_img = upload_and_select_images("upload_bg")
    if images is None:
        return

    if st.button("🎭 Remove Backgrounds", type="primary", use_container_width=True):
        out_images = []
        progress = st.progress(0, text="Initialising model…")
        for i, img in enumerate(images):
            progress.progress((i + 0.5) / len(images), text=f"Processing image {i + 1}/{len(images)}…")
            try:
                out_images.append(remove_background(img))
            except Exception as e:
                st.error(f"Failed on image {i + 1}: {e}")
                out_images.append(img)
        progress.empty()

        st.markdown("### Preview")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Before**")
            st.image(active_img, use_container_width=True)
        with col2:
            st.markdown("**After — Background Removed**")
            st.image(out_images[active_idx], use_container_width=True)

        st.markdown("### Download")
        if len(out_images) == 1:
            st.download_button(
                "⬇️ Download (PNG with transparency)",
                pil_to_bytes(out_images[0], "PNG"),
                file_name="bg_removed.png",
                mime="image/png",
            )
        else:
            st.download_button(
                "⬇️ Download all as ZIP",
                images_to_zip(out_images, "bg_removed", "PNG"),
                file_name="bg_removed_batch.zip",
                mime="application/zip",
            )


if __name__ == "__main__":
    main()
