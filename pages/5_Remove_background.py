import streamlit as st
from utils.bgremove import remove_background
from utils.common import pil_to_bytes, images_to_zip
from pages_shared import apply_dark_theme, hide_multipage_header, upload_and_select_images


def main():
    st.set_page_config(page_title="Remove Background", layout="wide")
    apply_dark_theme()
    hide_multipage_header()

    st.title("🎭 Remove Background")

    images, active_idx, active_img = upload_and_select_images("upload_bg")
    if images is None:
        return

    if st.button("Run background removal"):
        with st.spinner("Removing backgrounds..."):
            out_images = [remove_background(img) for img in images]

        st.markdown("### Preview")
        before_col, after_col = st.columns(2)

        with before_col:
            st.markdown("**Before**")
            st.image(active_img, use_container_width=True)

        with after_col:
            st.markdown("**After — Background Removed**")
            st.image(out_images[active_idx], use_container_width=True)

        st.markdown("### Download")
        if len(out_images) == 1:
            st.download_button(
                "⬇️ Download image",
                pil_to_bytes(out_images[0]),
                file_name="bg_removed.png",
            )
        else:
            zip_bytes = images_to_zip(
                out_images,
                file_prefix="bg_removed",
                format="PNG",
            )
            st.download_button(
                "⬇️ Download all as ZIP",
                zip_bytes,
                file_name="bg_removed_batch.zip",
            )

if __name__ == "__main__":
    main()