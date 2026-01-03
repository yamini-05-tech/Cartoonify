import streamlit as st
from payment_engine import handle_payment_flow
import base64
import os

st.set_page_config(page_title="Payment Page", layout="wide")

def payment_page():
    # Function to convert image to base64
    def get_base64_of_bin_file(bin_file):
        if not os.path.exists(bin_file):
            st.error(f"Background image file '{bin_file}' not found. Please ensure it's in the same directory.")
            st.stop()
        with open(bin_file, 'rb') as f:
            data = f.read()
        return base64.b64encode(data).decode()

    # Set background image
    img_path = r"Assets/sig.png"  # Update path if needed
    img_base64 = get_base64_of_bin_file(img_path)
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url('data:image/png;base64,{img_base64}') !important;
            background-size: cover !important;
            background-repeat: no-repeat !important;
            background-attachment: fixed !important;
            background-position: center !important;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

    # Centered payment container
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style="
            text-align:center;
            padding:30px;
            border-radius:12px;
            background: rgba(0,0,0,0.45);
            box-shadow: 0 8px 20px rgba(0,0,0,0.4);
        ">
            <h1 style="
                color: white;
                text-shadow: 2px 2px 8px rgba(0,0,0,0.9);
                margin: 0;
            ">
                Complete Your Payment
            </h1>
        </div>
        """, unsafe_allow_html=True)

        # Check if session data exists
        if "file_bytes" not in st.session_state or "download_name" not in st.session_state:
            st.warning("⚠️ No payment session found. Please go back and upload your file first.")
            if st.button("Go Back"):
                st.session_state.page = "home2"  # Adjust this to your upload/home page
                st.experimental_rerun()
            return

        # Process payment
        with st.spinner("Processing your payment..."):
            handle_payment_flow(
                file_bytes=st.session_state.file_bytes,
                download_name=st.session_state.download_name
            )

# Run the page if this file is executed
if __name__ == "__main__":
    payment_page()
