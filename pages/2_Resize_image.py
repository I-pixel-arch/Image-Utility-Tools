import streamlit as st
from utils.resize_crop import resize_image
from utils.common import pil_to_bytes, images_to_zip
from pages_shared import apply_dark_theme, hide_multipage_header, upload_and_select_images


def main():
    st.set_page_config(page_title="Resize Image", layout="wide")
    apply_dark_theme()
    hide_multipage_header()

    st.title("📏 Resize IMAGE")

    images, active_idx, active_img = upload_and_select_images("upload_resize")
    if images is None:
        return

    mode = st.radio("Resize by:", ["Percentage", "Dimensions"], horizontal=True)

    out_images = None

    if mode == "Percentage":
        pct = st.slider("Scale (%)", 10, 300, 100)
        if st.button("Run resize"):
            with st.spinner("Resizing images..."):
                out_images = [resize_image(img, percent=pct) for img in images]
    else:
        w, h = active_img.size
        new_w = st.number_input("Width", 1, 10000, w)
        new_h = st.number_input("Height", 1, 10000, h)
        if st.button("Run resize"):
            with st.spinner("Resizing images..."):
                out_images = [
                    resize_image(img, width=new_w, height=new_h) for img in images
                ]

    if out_images is None:
        return

    st.markdown("### Preview")
    before_col, after_col = st.columns(2)

    with before_col:
        st.markdown("**Before**")
        st.image(active_img, use_container_width=True)

    with after_col:
        st.markdown("**After — Resized**")
        st.image(out_images[active_idx], use_container_width=True)

    st.markdown("### Download")
    if len(out_images) == 1:
        st.download_button(
            "⬇️ Download resized image",
            pil_to_bytes(out_images[0]),
            file_name="resized.png",
        )
    else:
        zip_bytes = images_to_zip(
            out_images,
            file_prefix="resized",
            format="PNG",
        )
        st.download_button(
            "⬇️ Download all as ZIP",
            zip_bytes,
            file_name="resized_batch.zip",
        )


if __name__ == "__main__":
    main()
