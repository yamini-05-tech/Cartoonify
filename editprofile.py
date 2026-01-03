import streamlit as st
from database import update_user, save_profile_image, fetch_profile_image
import base64
import os

def edit_profile():
    st.set_page_config(layout="wide")

    # ----------- HELPERS -----------
    def image_to_base64(file):
        return base64.b64encode(file.read()).decode()

    def get_base64_of_bin_file(bin_file):
        if not os.path.exists(bin_file):
            st.error(f"Background image file '{bin_file}' not found. Please ensure it's in the same directory as this script.")
            st.stop()
        with open(bin_file, 'rb') as f:
            return base64.b64encode(f.read()).decode()

    # ----------- BACKGROUND IMAGE -----------
    img_path = os.path.join("Asserts", "de.png")
    img_base64 = get_base64_of_bin_file(img_path)
    st.markdown(f"""
        <style>
        .stApp {{
            background-image: url('data:image/png;base64,{img_base64}') !important;
            background-size: cover !important;
            background-repeat: no-repeat !important;
            background-attachment: fixed !important;
            background-position: center !important;
        }}
        </style>
    """, unsafe_allow_html=True)

    # ----------- CENTER FORM -----------
    col1, col2, col3 = st.columns([1, 4, 1])
    with col2:
        st.markdown("""
        <style>
        .main { background-color: white !important; }
        div[data-testid="stForm"] {
            background-color: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0px 0px 10px rgba(0,0,0,0.3);
        }
        label{ color:black !important; }
        h2, h3, p { color:black !important; }
        input { color:black !important; }
        submit,button[kind="secondary"], button[kind="primary"] {
            background-color: #008eaa !important;
            color: black !important;
            border-radius: 10px !important;
            border: none !important;
        }
        .edit-text-msg { color: #008eaa !important; font-size: 1rem !important; font-weight: 700 !important; text-align: center !important; }
        </style>
        """, unsafe_allow_html=True)

        st.title("Edit Profile")

        # ----------- LOAD CURRENT DATA -----------
        if "temp_profile_image" not in st.session_state:
            st.session_state.temp_profile_image = None

        user_id = st.session_state.get("user_id")
        username = st.session_state.get("username", "")
        cur_email = st.session_state.get("email", "")
        cur_gender = st.session_state.get("gender", "")
        cur_mobile = st.session_state.get("mobile", "")
        cur_location = st.session_state.get("location", "")

        # ----------- PROFILE IMAGE PREVIEW -----------
        if st.session_state.temp_profile_image:
            img_show = st.session_state.temp_profile_image
        else:
            db_image = fetch_profile_image(user_id) if user_id else None
            if db_image:
                img_show = db_image
            else:
                img_show = get_base64_of_bin_file(os.path.join("Asserts", "profile logo.png"))

        st.markdown(f"""
        <div style="display:flex; justify-content:center; margin-bottom:20px;">
            <img src="data:image/png;base64,{img_show}"
                 style="
                     width:220px;
                     height:220px;
                     border-radius:50%;
                     object-fit:cover;
                     border:5px solid #008eaa;
                 ">
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<p class='edit-text-msg'>Edit your details and click Save</p>", unsafe_allow_html=True)

        # ----------- IMAGE UPLOAD HANDLER -----------
        def on_image_upload():
            uploaded = st.session_state.profile_uploader
            if uploaded:
                st.session_state.temp_profile_image = image_to_base64(uploaded)

        st.file_uploader(
            "Upload Profile Picture",
            type=["png", "jpg", "jpeg"],
            key="profile_uploader",
            on_change=on_image_upload
        )

        # ----------- PROFILE FORM -----------
        with st.form("edit_profile_form"):
            new_username = st.text_input("Username", username)
            new_email = st.text_input("Email", cur_email)
            new_gender = st.text_input("Gender", cur_gender)
            new_mobile = st.text_input("Mobile", cur_mobile)
            new_location = st.text_input("Location", cur_location)

            st.write("-----")
            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")

            save = st.form_submit_button("Save Changes")

        # ----------- HANDLE FORM SUBMISSION -----------
        if save:
            result = update_user(
                old_username=username,
                new_username=new_username,
                email=new_email,
                gender=new_gender,
                mobile=new_mobile,
                location=new_location,
                current_password=current_password,
                new_password=new_password
            )

            if result == "success":
                if st.session_state.temp_profile_image:
                    save_profile_image(user_id, st.session_state.temp_profile_image)
                    st.session_state.temp_profile_image = None

                # Update session state
                st.session_state.username = new_username
                st.session_state.email = new_email
                st.session_state.gender = new_gender
                st.session_state.mobile = new_mobile
                st.session_state.location = new_location

                st.success("Profile updated successfully!")
                st.session_state.page = "profile"
                st.rerun()
            else:
                st.error("Update failed. Try again or check server logs.")

        if st.button("Back to Profile"):
            st.session_state.temp_profile_image = None
            st.session_state.page = "profile"
            st.rerun()
