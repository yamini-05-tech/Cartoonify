import streamlit as st
from database import verify_user, authenticate_user
import base64
import os

st.set_page_config(layout="wide")

def login_page():

    # ------------------ HELPERS ------------------
    def get_base64_of_bin_file(path):
        if not os.path.exists(path):
            st.error(f"Background image file '{path}' not found.")
            st.stop()
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()

    def get_base64_image(path):
        if not os.path.exists(path):
            st.error(f"Image file '{path}' not found.")
            st.stop()
        with open(path, "rb") as img:
            return base64.b64encode(img.read()).decode()

    # ------------------ BACKGROUND ------------------
    bg_img = get_base64_of_bin_file(os.path.join("Asserts", "log.png"))
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/png;base64,{bg_img}");
            background-size: cover;
            background-repeat: no-repeat;
            background-attachment: fixed;
            background-position: center;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([1,3,1])
    with col2:

        # ------------------ TITLE ------------------
        title_img = get_base64_image(os.path.join("Asserts", "anime_collage_by_cinos619.jpg"))
        st.markdown(
            """
            <div style="
                font-size:6rem;
                font-weight:1000;
                text-align:center;
                color:white;
                font-family:sans-serif;
                text-shadow:4px 6px 15px rgba(0,0,0,0.35);
            ">
                <br>Toonify
            </div>
            """,
            unsafe_allow_html=True
        )

        # ------------------ STYLES ------------------
        st.markdown("""
        <style>
        .main { background-color: white !important; }

        div[data-testid="stForm"] {
            background-color: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0px 0px 10px rgba(0,0,0,0.3);
        }

        label { color:black !important; }
        h2, h3, p { color:black !important; }
        input { color:black !important; }

        submit, button[kind="secondary"], button[kind="primary"] {
            background-color: #008eaa !important;
            color: black !important;
            border-radius: 10px !important;
            border: none !important;
        }
        </style>
        """, unsafe_allow_html=True)

        # ------------------ LOGIN FORM ------------------
        with st.form("login_form"):
            st.markdown("""
            <h1 style="
                font-size:3rem;
                text-align:center;
                font-weight:1000;
                font-family:sans-serif;
                text-shadow:4px 6px 15px rgba(0,0,0,0.35);
            ">
                Login
            </h1>
            """, unsafe_allow_html=True)

            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")

            if submitted:

                # ---------- ADMIN LOGIN ----------
                if username == "admin" and password == "@Admin1234":
                    st.success("🛡️ Admin logged in successfully!")
                    st.session_state.logged_in = True
                    st.session_state.is_admin = True
                    st.session_state.page = "admin"
                    st.rerun()

                # ---------- USER LOGIN ----------
                elif verify_user(username, password):
                    user = authenticate_user(username, password)

                    st.success(f"✅ Welcome, {username}!")
                    st.info("You can now access the Cartoonify app!")

                    st.session_state.logged_in = True
                    st.session_state.is_admin = False
                    st.session_state.user_id = user[0]
                    st.session_state.username = user[1]
                    st.session_state.email = user[2]
                    st.session_state.gender = user[3]
                    st.session_state.mobile = user[4]
                    st.session_state.location = user[5]

                    st.session_state.page = "home2"
                    st.rerun()

                # ---------- INVALID ----------
                else:
                    st.error("❌ Invalid username or password")

        # ------------------ NAV BUTTONS ------------------
        if st.button("Don't have an account? Create Account"):
            st.session_state.page = "signup"
            st.rerun()

        if st.button("Back to Home"):
            st.session_state.page = "home"
            st.rerun()
