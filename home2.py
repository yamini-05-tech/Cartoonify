import streamlit as st
import base64
import cv2
import numpy as np
from PIL import Image
import io
import os
import hashlib
import pandas as pd

from payment_engine import init_payment
from database import save_user_image_blob

from filters.cartoon import apply_cartoon_filter
from filters.mainani import apply_anime_jp_face
from filters.sketch import apply_pencil_sketch_bw
from filters.anime import apply_anime_filter
from filters.ghibli import apply_ghibli_style
from filters.effects import (
    apply_sepia,
    apply_vignette,
    apply_deep_oil_painting,
    apply_grayscale
)

st.set_page_config(layout="wide")

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------
def get_base64_of_bin_file(path):
    if not os.path.exists(path):
        st.error(f"File not found: {path}")
        st.stop()
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def pil_to_cv2(pil_image):
    rgb = np.array(pil_image.convert("RGB"))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

def cv2_to_pil(cv_img):
    return Image.fromarray(cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB))

def convert_image_to_bytes(cv_img, fmt="PNG"):
    pil_img = cv2_to_pil(cv_img)
    buf = io.BytesIO()
    pil_img.save(buf, format=fmt)
    return buf.getvalue()

# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------
def home2_page():

    # ---------- BACKGROUND ----------
    bg_img = get_base64_of_bin_file(os.path.join("Asserts", "de.png"))
    st.markdown(f"""
    <style>
    .stApp {{
        background-image: url("data:image/png;base64,{bg_img}");
        background-size: cover;
        background-repeat: no-repeat;
        background-attachment: fixed;
        background-position: center;
    }}
    </style>
    """, unsafe_allow_html=True)

    # ---------- BUTTON STYLE ----------
    st.markdown("""
    <style>
    div.stButton > button {
        background-color: #0077b6;
        color: white;
        border-radius: 10px;
        padding: 0.8rem 1.5rem;
        font-size: 1.1rem;
        font-weight: 600;
        border: none;
        transition: 0.3s;
    }
    div.stButton > button:hover {
        background-color: #0096c7;
        transform: scale(1.08);
    }
    </style>
    """, unsafe_allow_html=True)

    # ---------- TOP NAV ----------
    col1, col2, col3 = st.columns([8,1,1])
    with col2:
        if st.button("Pricing"):
            st.session_state.page = "pricing"
            st.rerun()
    with col3:
        if st.button("Profile"):
            st.session_state.page = "profile"
            st.rerun()

    # ---------- HERO VIDEO ----------
    video_base64 = get_base64_of_bin_file(os.path.join("Asserts", "Turn your photos into art.mp4"))
    st.markdown(f"""
    <video autoplay loop muted playsinline style="width:100%;">
        <source src="data:video/mp4;base64,{video_base64}" type="video/mp4">
    </video>
    """, unsafe_allow_html=True)

    # ---------- TITLE ----------
    st.markdown(f"""
    <h2 style="text-align:center; font-size:4rem; color:#0077b6;">
        Welcome to Toonify {st.session_state.get("username","")}!
    </h2>
    """, unsafe_allow_html=True)

    # ---------- SESSION STATE ----------
    for key in [
        "uploaded_file","original_image","converted_image",
        "last_filter","file_id","show_advanced"
    ]:
        if key not in st.session_state:
            st.session_state[key] = None

    # ---------- UPLOAD ----------
    uploaded = st.file_uploader("Upload Image", ["jpg","jpeg","png"])
    if uploaded:
        file_bytes = uploaded.getvalue()
        file_hash = hashlib.md5(file_bytes).hexdigest()

        if st.session_state.file_id != file_hash:
            st.session_state.converted_image = None
            st.session_state.file_id = file_hash

        pil_img = Image.open(uploaded)
        st.session_state.original_image = pil_to_cv2(pil_img)

    # ---------- FILTER SELECT ----------
    FILTER_PRICES = {
        "Cartoon Effect": 35,
        "Black Sketch Effect": 35,
        "Shoujo Anime Style": 50,
        "Ghibli Style": 50,
        "Soft Vector Portrait": 45,
        "Sepia / Vintage": 10,
        "Vignette Effect": 10,
        "Oil Painting": 30,
        "Grayscale": 20,
    }

    filter_option = st.selectbox("Select a style", list(FILTER_PRICES.keys()))
    st.session_state.payment_amount = FILTER_PRICES[filter_option]

    # ---------- BUTTONS ----------
    colA, colB = st.columns([1,1])
    with colA:
        convert_btn = st.button("✨ Cartoonify")
    with colB:
        adv_btn = st.button("Advanced Settings")

    # ---------- APPLY FILTER ----------
    def apply_filter(img):
        if filter_option == "Cartoon Effect":
            return apply_cartoon_filter(img)
        if filter_option == "Black Sketch Effect":
            return apply_pencil_sketch_bw(img)
        if filter_option == "Soft Vector Portrait":
            return apply_anime_filter(img)
        if filter_option == "Sepia / Vintage":
            return apply_sepia(img)
        if filter_option == "Vignette Effect":
            return apply_vignette(img)
        if filter_option == "Oil Painting":
            return apply_deep_oil_painting(img)
        if filter_option == "Grayscale":
            return apply_grayscale(img)
        if filter_option == "Shoujo Anime Style":
            return apply_anime_jp_face(img)
        if filter_option == "Ghibli Style":
            return apply_ghibli_style(img)
        return img

    if convert_btn and st.session_state.original_image is not None:
        with st.spinner("Applying filter..."):
            result = apply_filter(st.session_state.original_image)
            st.session_state.converted_image = result

            save_user_image_blob(
                st.session_state.user_id,
                filter_option,
                convert_image_to_bytes(st.session_state.original_image),
                convert_image_to_bytes(result)
            )

    # ---------- DISPLAY ----------
    if st.session_state.original_image is not None:
        if st.session_state.converted_image is not None:
            col1, col2 = st.columns(2)
            col1.image(cv2_to_pil(st.session_state.original_image), caption="Original", width="stretch")
            col2.image(cv2_to_pil(st.session_state.converted_image), caption="Cartoonified", width="stretch")

            bytes_img = convert_image_to_bytes(st.session_state.converted_image)
            init_payment(
                button_label="Download Cartoonified Image",
                file_bytes=bytes_img,
                download_name="toonified_image.png"
            )
        else:
            st.image(cv2_to_pil(st.session_state.original_image), caption="Original", width="stretch")
