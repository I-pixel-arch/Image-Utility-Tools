import streamlit as st

def apply_custom_css():
    st.markdown(
        """
        <style>
        /* Global App Styling */
        .stApp {
            background-color: #020617 !important;
            color: #f9fafb !important;
        }
        
        /* BUTTON CONTAINER STYLING */
        div.stButton > button:first-child {
            background-color: #020617;
            color: #f9fafb;
            border: 1px solid #1e293b;
            border-radius: 20px;
            padding: 16px;             /* Slightly more padding */
            width: 100%;
            min-height: 150px;         /* Taller to fit the massive icon */
            text-align: left;
            transition: all 0.2s ease-in-out;
            display: block; 
        }

        /* TEXT STYLING INSIDE BUTTON */
        div.stButton > button:first-child p {
            font-size: 16px;           
            line-height: 1.6;
            margin: 0;                 
            white-space: pre-wrap;     
        }

        /* TARGET THE ICON (The First Line) */
        div.stButton > button:first-child p::first-line {
            font-size: 30px;           /* <--- UPDATED: MUCH LARGER ICON */
            line-height: 1.1;          /* Tighter line height for the icon */
            font-weight: bold;
        }

        /* Hover Effect */
        div.stButton > button:first-child:hover {
            border-color: #3b82f6;
            background-color: #0f172a;
            transform: translateY(-4px);
            box-shadow: 0 10px 25px rgba(0,0,0,0.5);
            color: #3b82f6;
        }
        
        /* Focus State */
        div.stButton > button:first-child:focus {
            border-color: #3b82f6;
            box-shadow: none;
            color: #3b82f6;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

def main():
    st.set_page_config(page_title="Image Toolkit", layout="wide")
    apply_custom_css()

    st.title("❤️ IMG Utility Tools")
    st.markdown("#### Choose a tool to get started")
    st.write("") 

    tools = [
        ("1_Compress_image.py", "🗜️", "Compress Image", "Reduce file size with good quality."),
        ("2_Resize_image.py", "📏", "Resize Image", "Resize by pixels or percentage."),
        ("3_Crop_image.py", "✂️", "Crop Image", "Drag a rectangle to crop."),
        ("4_Convert_format.py", "🔁", "Convert FORMAT", "Convert JPG, PNG, WEBP."),
        ("5_Remove_background.py", "🎭", "Remove Background", "Remove backgrounds objects."),
        ("6_Watermark_removal.py", "🧼", "Remove Watermark", "Erase logos & text watermarks."),
    ]

    for i in range(0, len(tools), 3):
        cols = st.columns(3)
        
        for idx, (page_file, icon, title, desc) in enumerate(tools[i:i+3]):
            with cols[idx]:
                button_label = f"{icon}\n\n{title}\n{desc}"
                
                if st.button(button_label, key=f"btn_{page_file}", use_container_width=True):
                    st.switch_page(f"pages/{page_file}")
                
                st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()