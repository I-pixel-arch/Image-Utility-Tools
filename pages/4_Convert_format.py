# pages/4_Convert_format.py
import streamlit as st
from utils.conversion import convert_format
from utils.common import pil_to_bytes, images_to_zip
from pages_shared import apply_dark_theme, hide_multipage_header, upload_and_select_images


def main():
    st.set_page_config(page_title="Convert Format", layout="wide")
    apply_dark_theme()
    hide_multipage_header()

    st.title("🔁 Convert FORMAT")

    images, active_idx, active_img = upload_and_select_images("upload_convert")
    if images is None:
        return

    fmt = st.selectbox("Output format", ["JPEG", "PNG", "WEBP"])
    fmt_ext = fmt.lower()

    out_images = None

    if st.button("Run conversion"):
        with st.spinner("Converting images..."):
            out_images = [convert_format(img, fmt)[0] for img in images]

    if out_images is None:
        return

    st.markdown("### Preview")
    before_col, after_col = st.columns(2)

    with before_col:
        st.markdown("**Before**")
        st.image(active_img, use_container_width=True)

    with after_col:
        st.markdown(f"**After — {fmt}**")
        st.image(out_images[active_idx], use_container_width=True)

    st.markdown("### Download")
    if len(out_images) == 1:
        st.download_button(
            f"⬇️ Download as {fmt}",
            pil_to_bytes(out_images[0], format=fmt),
            file_name=f"converted.{fmt_ext}",
        )
    else:
        mem = images_to_zip(
            out_images,
            file_prefix="converted",
            format=fmt,
            ext=fmt_ext,
        )
        st.download_button(
            "⬇️ Download all as ZIP",
            mem,
            file_name="converted_batch.zip",
        )


if __name__ == "__main__":
    main()