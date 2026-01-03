import json
import streamlit as st 
from streamlit_lottie import st_lottie 
import base64
import streamlit.components.v1 as components
import textwrap

st.set_page_config(
    page_title="Toonify App",
    layout="wide",
    page_icon="Asserts/Black White Minimalist Professional Initial Logo (1).png"
)

# Disable theme changes by hiding the menu
st.markdown("""
  <style>
  #MainMenu {visibility: hidden;}
  </style>
  """, unsafe_allow_html=True)

# Initialize page state (default to home)
if "page" not in st.session_state:
    st.session_state.page = "home"

# Helper to encode image to base64
def get_base64_image(path):
    with open(path, "rb") as img:
        return base64.b64encode(img.read()).decode()

def home_page(): 
    # Helper to handle missing background
    def get_base64_of_bin_file(bin_file):
        try:
            with open(bin_file, 'rb') as f:
                data = f.read()
            return base64.b64encode(data).decode()
        except FileNotFoundError:
            st.error(f"Background image file '{bin_file}' not found. Please ensure it's in the same directory as this script.")
            st.stop()

    # Background image
    img_path = r"Asserts/de.png"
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

    # Slideshow images
    img1 = get_base64_image("Asserts/anime_natue.webp")
    img2 = get_base64_image("Asserts/oilt.png")
    img3 = get_base64_image("Asserts/sepia_filterfront.webp")
    img4 = get_base64_image("Asserts/car.jpg")
    img5 = get_base64_image("Asserts/soujostyle.png")
    img6 = get_base64_image("Asserts/grayscale.jpg")
    img7 = get_base64_image("Asserts/turn-a-blonde-hair-woman-wearing-blue-shirt-image-into-ghibli-style.webp")

    slideshow_html = f"""
<style>
.slideshow-container {{
  margin-top: 2rem;
  max-width: 900px;
  max-height: 500px;
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0,0,0,0.25);
}}

.mySlides {{
  display: none;
}}

.mySlides img {{
  width: 100%;
  border-radius: 12px;
}}

.fade {{
  animation-name: fadeEffect;
  animation-duration: 1.3s;
}}

@keyframes fadeEffect {{
  from {{ opacity: 0.4; }}
  to {{ opacity: 1; }}
}}

.text {{
  color: white;
  font-size: 17px;
  padding: 10px;
  position: absolute;
  bottom: 10px;
  width: 100%;
  text-align: center;
  background: rgba(0,0,0,0.35);
  border-radius: 0 0 12px 12px;
}}

.dots-wrapper {{
  text-align: center;
  margin-top: 12px;
}}

.dot {{
  height: 14px;
  width: 14px;
  margin: 0 4px;
  background-color: #bbb;
  border-radius: 50%;
  display: inline-block;
  transition: 0.4s;
}}

.active-dot {{
  background-color: #717171;
}}
</style>

<div class="slideshow-container">
  <div class="mySlides fade">
    <img src="data:image/png;base64,{img2}">
    <div class="text">Oil Painting</div>
  </div>
  <div class="mySlides fade">
    <img src="data:image/png;base64,{img5}" style="width:100; height:420px; object-fit:cover;">
    <div class="text">Soujo Anime Style</div>
  </div>
  <div class="mySlides fade">
    <img src="data:image/webp;base64,{img7}" style="width:100; height:420px; object-fit:cover;">
    <div class="text">Ghibli Style</div>
  </div>
  <div class="mySlides fade">
    <img src="data:image/webp;base64,{img1}">
    <div class="text">Soft vector portrait</div>
  </div>
  <div class="mySlides fade">
    <img src="data:image/webp;base64,{img3}" style="width:100; height:420px; object-fit:cover;">
    <div class="text">Vintage Effect</div>
  </div>
  <div class="mySlides fade">
    <img src="data:image/jpg;base64,{img4}" style="width:100; height:420px; object-fit:cover;">
    <div class="text">Cartoonizer</div>
  </div>
  <div class="mySlides fade">
    <img src="data:image/jpg;base64,{img6}" style="width:100; height:420px; object-fit:cover;">
    <div class="text">Grayscale Effect</div>
  </div>
</div>

<div class="dots-wrapper">
  <span class="dot"></span>
  <span class="dot"></span>
  <span class="dot"></span>
  <span class="dot"></span>
  <span class="dot"></span>
  <span class="dot"></span>
  <span class="dot"></span>
</div>

<script>
let slideIndex = 0;
showSlides();
function showSlides() {{
  let slides = document.getElementsByClassName("mySlides");
  let dots = document.getElementsByClassName("dot");
  for (let i = 0; i < slides.length; i++) slides[i].style.display = "none";
  slideIndex++;
  if (slideIndex > slides.length) slideIndex = 1;
  for (let i = 0; i < dots.length; i++) dots[i].classList.remove("active-dot");
  slides[slideIndex-1].style.display = "block";
  dots[slideIndex-1].classList.add("active-dot");
  setTimeout(showSlides, 2500);
}}
</script>
"""
    
    # Add rest of your homepage HTML components here as in your code (images, steps, FAQ, footer)
    # For brevity, I didn't repeat all of it, but you can paste your full HTML sections here exactly as in your code

    col1, col2 = st.columns([7, 1])
    with col2:
        if st.button("Go to Login"):
            st.session_state.page = "login"
            st.rerun()

def main():
    page = st.session_state.page

    if page == "home":
        home_page()
    elif page == "login":
        import login
        login.login_page()
    elif page == "signup":
        import signup
        signup.signup_page()
    elif page == "home2":
        import home2
        home2.home2_page()
    elif page == "profile":
        import profile
        profile.profile_page()
    elif st.session_state.page == "history":
        import profile
        profile.history_page()
    elif page == "admin":
        import admin
        admin.admin_page()
    elif page == "edit_profile":
        import editprofile
        editprofile.edit_profile()
    elif page == "payment":
        import payment
        payment.payment_page()
    elif st.session_state.page == "pricing":
        import home2
        home2.pricing_page()
    else:
        st.error("Page Not Found")

if __name__ == "__main__":
    main()
