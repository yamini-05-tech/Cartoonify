# signup.py
import streamlit as st
import re
from database import add_user
import base64

st.set_page_config(layout="wide")

def is_strong_password(password: str) -> bool:
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[0-9]", password):
        return False
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False
    return True


def signup_page():
    c1, c2, c3 = st.columns([1, 4, 1])
    with c2:

        def get_base64_of_bin_file(bin_file):
            try:
                with open(bin_file, 'rb') as f:
                    data = f.read()
                return base64.b64encode(data).decode()
            except FileNotFoundError:
                st.error(
                    f"Background image file '{bin_file}' not found. Please ensure it's in the same directory."
                )
                st.stop()

        img_path = r"Asserts\sig.png"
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

        def get_base64_image(path):
            with open(path, "rb") as img:
                return base64.b64encode(img.read()).decode()

        st.markdown("""
        <style>
        div[data-testid="stForm"] {
            background-color: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0px 0px 10px rgba(0,0,0,0.3);
        }

        label, h1, h2, h3, p, input {
            color: black !important;
        }

        button[kind="primary"], button[kind="secondary"] {
            background-color: #008eaa !important;
            color: black !important;
            border-radius: 10px !important;
            border: none !important;
        }
        </style>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style="
            font-size:6rem;
            font-weight:1000;
            text-align:center;
            color:white;
            font-family:sans-serif;
            text-shadow: 4px 6px 15px rgba(0,0,0,0.35);
        ">
            Toonify
        </div>
        """, unsafe_allow_html=True)

        # Session defaults
        for key in ["username", "email", "gender", "mobile", "location", "password", "confirm"]:
            if key not in st.session_state:
                st.session_state[key] = ""

        with st.form("signup_form"):
            st.markdown("""
            <h1 style="
                text-align:center;
                font-weight:1000;
                font-size:3rem;
                font-family:sans-serif;
                text-shadow: 4px 6px 15px rgba(0,0,0,0.35);
            ">Create Account</h1>
            """, unsafe_allow_html=True)

            username = st.text_input("Username", value=st.session_state.username)
            email = st.text_input("Email", value=st.session_state.email)

            co1, co2 = st.columns(2)
            with co1:
                gender = st.selectbox(
                    "Gender",
                    ["Select", "Male", "Female", "Other"],
                    index=["Select", "Male", "Female", "Other"].index(
                        st.session_state.gender if st.session_state.gender else "Select"
                    )
                )
            with co2:
                mobile = st.text_input("Mobile Number", value=st.session_state.mobile)

            location = st.text_input("Location", value=st.session_state.location)

            col1, col2 = st.columns(2)
            with col1:
                password = st.text_input("Password", type="password", value=st.session_state.password)
            with col2:
                confirm_password = st.text_input("Confirm Password", type="password", value=st.session_state.confirm)

            submitted = st.form_submit_button("Create Account")

            if submitted:
                st.session_state.update({
                    "username": username,
                    "email": email,
                    "gender": gender,
                    "mobile": mobile,
                    "location": location,
                    "password": password,
                    "confirm": confirm_password
                })

                if not all([username, email, gender, mobile, location, password, confirm_password]):
                    st.error("❌ Fill all fields")
                    return

                if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                    st.error("❌ Invalid email format")
                    return

                if password != confirm_password:
                    st.error("❌ Passwords do not match")
                    return

                if len(mobile) != 10:
                    st.error("❌ Enter valid mobile number")
                    return

                if not is_strong_password(password):
                    st.error("""
❌ Weak Password!
- 8+ characters  
- 1 uppercase  
- 1 lowercase  
- 1 number  
- 1 special character
""")
                    return

                try:
                    result = add_user(username, email, gender, mobile, location, password)
                    if result == "exists":
                        st.error("❌ Username or email already exists.")
                    elif result == "success":
                        st.success("✅ Account created successfully!")
                        st.session_state.page = "login"
                        st.rerun()
                    else:
                        st.error("❌ Database error")
                except Exception as e:
                    st.error(f"❌ Unexpected error: {e}")

        if st.button("Already have an account? Login"):
            st.session_state.page = "login"
            st.rerun()
