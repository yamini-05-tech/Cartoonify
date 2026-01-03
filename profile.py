import streamlit as st
from database import get_connection
import base64


# ---------- FETCH PROFILE IMAGE ----------
def fetch_profile_image(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT image_data
        FROM user_images
        WHERE user_id = %s
        ORDER BY id DESC
        LIMIT 1
        """,
        (user_id,)
    )

    result = cursor.fetchone()
    cursor.close()
    conn.close()

    return result[0] if result else None


# ---------- UPLOAD PROFILE IMAGE ----------
def upload_profile_image(user_id, image_bytes):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO user_images (user_id, image_data)
        VALUES (%s, %s)
        """,
        (user_id, image_bytes)
    )

    conn.commit()
    cursor.close()
    conn.close()


# ---------- PROFILE PAGE ----------
def profile_page():
    st.title("👤 User Profile")

    user_id = st.session_state.get("user_id")

    if not user_id:
        st.warning("Please login first")
        return

    # 🔹 Fetch user info
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if not user:
        st.error("User not found")
        return

    # 🔹 Profile Image
    st.subheader("Profile Picture")

    db_image = fetch_profile_image(user_id)

    if db_image:
        encoded = base64.b64encode(db_image).decode()
        st.image(f"data:image/png;base64,{encoded}", width=150)
    else:
        st.info("No profile image uploaded")

    uploaded_file = st.file_uploader(
        "Upload Profile Image",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_file:
        upload_profile_image(user_id, uploaded_file.read())
        st.success("Profile image uploaded successfully")
        st.rerun()

    # 🔹 User Details
    st.subheader("User Information")
    st.text(f"Username : {user['username']}")
    st.text(f"Email    : {user['email']}")
    st.text(f"Gender   : {user['gender']}")
    st.text(f"Mobile   : {user['mobile']}")
    st.text(f"Location : {user['location']}")
