import streamlit as st

_CSS = """
<style>
.stApp {
    background-color: #020617 !important;
    color: #f9fafb !important;
}
[data-testid="stNavigation"],
[data-testid="stSidebarNav"] { display: none !important; }

div.stButton > button {
    background-color: #0f172a;
    color: #f9fafb;
    border: 1px solid #1e293b;
    border-radius: 16px;
    padding: 20px 16px;
    width: 100%;
    min-height: 160px;
    text-align: left;
    transition: border-color 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease, color 0.2s ease;
    display: block;
    white-space: pre-wrap;
    line-height: 1.6;
}

div.stButton > button p:first-child {
    font-size: 15px;
    line-height: 1.6;
    margin: 0;
}

div.stButton > button:hover {
    border-color: #3b82f6;
    background-color: #0a1628;
    transform: translateY(-3px);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.6);
    color: #93c5fd;
}
div.stButton > button:focus:not(:active) {
    border-color: #3b82f6;
    box-shadow: 0 0 0 2px rgba(59,130,246,0.35);
    color: #93c5fd;
}
</style>
"""

TOOLS: list[tuple[str, str, str, str]] = [
    ("1_Compress_image.py",    "🗜️",  "Compress",          "Reduce file size via K-Means colour quantisation."),
    ("2_Resize_image.py",      "📏",  "Resize",            "Scale by percentage or exact pixel dimensions."),
    ("3_Crop_image.py",        "✂️",  "Crop",              "Drag-to-crop with preset aspect ratios."),
    ("4_Convert_format.py",    "🔁",  "Convert Format",    "Convert between JPG, PNG, and WEBP."),
    ("5_Remove_background.py", "🎭",  "Remove Background", "AI-powered background removal (U²-Net)."),
    ("6_Watermark_removal.py", "🧼",  "Remove Watermark",  "Auto or manual inpainting to erase logos & text."),
]

def main() -> None:
    st.set_page_config(page_title="IMG Toolkit", layout="wide", page_icon="🖼️")
    st.markdown(_CSS, unsafe_allow_html=True)

    st.title("🖼️ IMG Utility Toolkit")
    st.markdown(
        "<p style='color:#94a3b8;font-size:15px;margin-top:-8px;'>"
        "Six tools for everyday image processing — all local, no data leaves your machine."
        "</p>",
        unsafe_allow_html=True,
    )
    st.write("")

    cols_per_row = 3
    for row_start in range(0, len(TOOLS), cols_per_row):
        row = TOOLS[row_start: row_start + cols_per_row]
        cols = st.columns(cols_per_row)
        for col, (page_file, icon, title, desc) in zip(cols, row):
            with col:
                label = f"{icon}  {title}\n\n{desc}"
                if st.button(label, key=f"tool_{page_file}", use_container_width=True):
                    st.switch_page(f"pages/{page_file}")
                st.markdown("<div style='margin-bottom:16px'></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
