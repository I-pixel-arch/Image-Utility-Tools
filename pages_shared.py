import streamlit as st
from PIL import Image


_DARK_CSS = """
<style>
.stApp { background-color: #020617 !important; color: #f9fafb !important; }
.block-container { padding-top: 1.5rem; }

[data-testid="stNavigation"]       { display: none !important; }
[data-testid="stSidebarNav"]       { display: none !important; }
section[data-testid="stSidebar"] > div:first-child > ul { display: none !important; }

[data-testid="stFileUploader"] {
    background: #0f172a;
    border: 1px dashed #334155;
    border-radius: 12px;
    padding: 8px;
}

[data-testid="stSlider"] > div > div > div > div { background: #3b82f6; }
</style>
"""

_BUTTON_CSS = """
<style>
div[data-testid="stButton"].back-btn > button {
    background: transparent;
    border: 1px solid #334155;
    border-radius: 8px;
    color: #94a3b8;
    font-size: 13px;
    padding: 4px 12px;
}
div[data-testid="stButton"].back-btn > button:hover {
    border-color: #3b82f6;
    color: #3b82f6;
}
</style>
"""


def apply_dark_theme() -> None:
    st.markdown(_DARK_CSS, unsafe_allow_html=True)


def hide_multipage_header() -> None:
    pass


def back_button(label: str = "← Home") -> None:
    st.markdown(_BUTTON_CSS, unsafe_allow_html=True)
    if st.button(label, key="__back__"):
        st.switch_page("home.py")

def upload_and_select_images(
    key: str,
    label: str = "Upload images",
) -> tuple[list[Image.Image] | None, int | None, Image.Image | None]:
    uploaded = st.file_uploader(
        label,
        type=["png", "jpg", "jpeg", "webp"],
        accept_multiple_files=True,
        key=key,
    )

    if not uploaded:
        st.info("Upload one or more images to begin.", icon="📂")
        return None, None, None

    images: list[Image.Image] = []
    for f in uploaded:
        try:
            images.append(Image.open(f).convert("RGBA"))
        except Exception as exc:
            st.warning(f"Could not open **{f.name}**: {exc}")

    if not images:
        st.error("None of the uploaded files could be opened.")
        return None, None, None

    active_key = f"{key}_active_index"
    if active_key not in st.session_state:
        st.session_state[active_key] = 0

    if st.session_state[active_key] >= len(images):
        st.session_state[active_key] = 0

    if len(images) > 1:
        st.markdown("#### Select image to edit")
        max_cols = 4
        for row_start in range(0, len(images), max_cols):
            row_slice = images[row_start: row_start + max_cols]
            cols = st.columns(len(row_slice))
            for offset, (col, img) in enumerate(zip(cols, row_slice)):
                img_idx = row_start + offset
                thumb = img.copy()
                thumb.thumbnail((120, 120))
                with col:
                    is_active = st.session_state[active_key] == img_idx
                    label_str = f"{'✅ ' if is_active else ''}#{img_idx + 1}"
                    if st.button(label_str, key=f"{key}_thumb_{img_idx}"):
                        st.session_state[active_key] = img_idx
                        st.rerun()
                    st.image(thumb)

    idx = st.session_state[active_key]
    return images, idx, images[idx]
