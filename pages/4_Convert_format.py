import streamlit as st
from utils.conversion import convert_format
from utils.common import pil_to_bytes, images_to_zip
from pages_shared import apply_dark_theme, back_button, upload_and_select_images


def main() -> None:
    st.set_page_config(page_title="Convert Format", layout="wide", page_icon="🔁")
    apply_dark_theme()
    back_button()

    st.title("🔁 Convert Format")

    images, active_idx, active_img = upload_and_select_images("upload_convert")
    if images is None:
        return

    fmt = st.selectbox("Output format", ["JPEG", "PNG", "WEBP"])
    fmt_ext = fmt.lower()

    out_images = None
    shown_warning = False

    if st.button("🔁 Run Conversion", type="primary", use_container_width=True):
        out_images = []
        with st.spinner("Converting…"):
            for img in images:
                converted, _, warning = convert_format(img, fmt)
                out_images.append(converted)
                if warning and not shown_warning:
                    st.warning(warning)
                    shown_warning = True

    if out_images is None:
        return

    st.markdown("### Preview")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Before**")
        st.image(active_img, use_container_width=True)
    with col2:
        st.markdown(f"**After — {fmt}**")
        st.image(out_images[active_idx], use_container_width=True)

    st.markdown("### Download")
    if len(out_images) == 1:
        st.download_button(
            f"⬇️ Download as {fmt}",
            pil_to_bytes(out_images[0], format=fmt),
            file_name=f"converted.{fmt_ext}",
            mime=f"image/{fmt_ext}",
        )
    else:
        st.download_button(
            "⬇️ Download all as ZIP",
            images_to_zip(out_images, "converted", fmt, fmt_ext),
            file_name="converted_batch.zip",
            mime="application/zip",
        )


if __name__ == "__main__":
    main()
