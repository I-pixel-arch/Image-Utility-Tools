import streamlit as st
from utils.resize_crop import resize_image
from utils.common import pil_to_bytes, images_to_zip
from pages_shared import apply_dark_theme, back_button, upload_and_select_images


def main() -> None:
    st.set_page_config(page_title="Resize Image", layout="wide", page_icon="📏")
    apply_dark_theme()
    back_button()

    st.title("📏 Resize Image")

    images, active_idx, active_img = upload_and_select_images("upload_resize")
    if images is None:
        return

    mode = st.radio("Resize by:", ["Percentage", "Dimensions"], horizontal=True)

    out_images: list | None = None

    if mode == "Percentage":
        pct = st.slider("Scale (%)", min_value=1, max_value=400, value=100)
        new_w = max(1, int(active_img.width * pct / 100))
        new_h = max(1, int(active_img.height * pct / 100))
        st.caption(f"Output size: **{new_w} × {new_h} px**")

        if st.button("📏 Run Resize", type="primary", use_container_width=True):
            with st.spinner("Resizing…"):
                try:
                    out_images = [resize_image(img, percent=pct) for img in images]
                except Exception as e:
                    st.error(f"Resize failed: {e}")
                    return
    else:
        w, h = active_img.size
        col_w, col_h = st.columns(2)
        with col_w:
            new_w = st.number_input("Width (px)", min_value=1, max_value=10_000, value=w)
        with col_h:
            new_h = st.number_input("Height (px)", min_value=1, max_value=10_000, value=h)

        if st.button("📏 Run Resize", type="primary", use_container_width=True):
            with st.spinner("Resizing…"):
                try:
                    out_images = [resize_image(img, width=new_w, height=new_h) for img in images]
                except Exception as e:
                    st.error(f"Resize failed: {e}")
                    return

    if out_images is None:
        return

    st.markdown("### Preview")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Before**")
        st.image(active_img, use_container_width=True)
    with col2:
        st.markdown("**After**")
        st.image(out_images[active_idx], use_container_width=True)

    st.markdown("### Download")
    if len(out_images) == 1:
        st.download_button(
            "⬇️ Download resized image",
            pil_to_bytes(out_images[0]),
            file_name="resized.png",
            mime="image/png",
        )
    else:
        st.download_button(
            "⬇️ Download all as ZIP",
            images_to_zip(out_images, "resized", "PNG"),
            file_name="resized_batch.zip",
            mime="application/zip",
        )


if __name__ == "__main__":
    main()
