from io import BytesIO
from PIL import Image


def _get_session():
    try:
        import streamlit as st
        if "_rembg_session" not in st.session_state:
            from rembg import new_session
            st.session_state["_rembg_session"] = new_session(model_name="u2net")
        return st.session_state["_rembg_session"]
    except Exception:
        from rembg import new_session
        return new_session(model_name="u2net")


def remove_background(img: Image.Image) -> Image.Image:
    from rembg import remove

    buf = BytesIO()
    img.save(buf, format="PNG")
    raw = buf.getvalue()

    result_bytes = remove(raw, session=_get_session())
    return Image.open(BytesIO(result_bytes)).convert("RGBA")
