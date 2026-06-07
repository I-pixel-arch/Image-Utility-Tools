import streamlit as st
from PIL import Image

def apply_dark_theme():
    st.markdown(
        """
    <style>
    .stApp {
        background-color: #020617 !important;
        color: #f9fafb !important;
    }
    .block-container { padding-top: 1.5rem; }
    </style>
    """,
        unsafe_allow_html=True,
    )


def hide_multipage_header():
    st.markdown(
        """
    <style>
        [data-testid="stNavigation"] { display: none !important; }
        .st-emotion-cache-18ni7ap { display: none !important; }
    </style>
    """,
        unsafe_allow_html=True,
    )

def upload_and_select_images(key: str):
    uploaded = st.file_uploader(
        "Upload images",
        type=["png", "jpg", "jpeg", "webp"],
        accept_multiple_files=True,
        key=key,
    )

    if not uploaded:
        st.info("Upload one or more images to begin.")
        return None, None, None

    images = [Image.open(f).convert("RGBA") for f in uploaded]

    st.markdown("#### Select image to edit")

    active_key = f"{key}_active_index"
    if active_key not in st.session_state:
        st.session_state[active_key] = 0

    if st.session_state[active_key] >= len(images):
        st.session_state[active_key] = 0

    max_cols = 4
    for row_start in range(0, len(images), max_cols):
        row_count = min(max_cols, len(images) - row_start)
        cols = st.columns(row_count)

        for offset in range(row_count):
            img_idx = row_start + offset
            img = images[img_idx]

            thumb = img.copy()
            thumb.thumbnail((120, 120))

            with cols[offset]:
                if st.button(f"Use {img_idx + 1}", key=f"{key}_thumb_{img_idx}"):
                    st.session_state[active_key] = img_idx
                st.image(thumb, caption=f"{img_idx + 1}")

    idx = st.session_state[active_key]
    return images, idx, images[idx]