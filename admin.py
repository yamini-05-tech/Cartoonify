import streamlit as st
import mysql.connector
import os
import shutil
from PIL import Image, ImageOps
import pandas as pd
import base64
from database import get_connection, fetch_profile_image
import io

st.set_page_config(layout="wide", page_title="Admin Dashboard", page_icon="🛡️")


def pil_to_base64(img):
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()


def resize_to_square(image, size=220):
    return ImageOps.fit(
        image,
        (size, size),
        Image.Resampling.LANCZOS,
        centering=(0.5, 0.5)
    )


def load_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email FROM users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return users


def load_user_details(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT username, email, gender, mobile, location 
        FROM users WHERE id=%s
    """, (user_id,))
    info = cursor.fetchone()

    cursor.execute("""
        SELECT original_image, converted_image, filter_used, created_at
        FROM user_images
        WHERE user_id=%s
        ORDER BY created_at DESC
    """, (user_id,))
    images = cursor.fetchall()

    cursor.close()
    conn.close()

    return info, images


def get_total_revenue():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(amount) FROM payments WHERE status='SUCCESS'")
    total = cursor.fetchone()[0] or 0
    cursor.close()
    conn.close()
    return total


def get_user_revenue(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT SUM(amount) FROM payments
        WHERE user_id=%s AND status='SUCCESS'
    """, (user_id,))
    total = cursor.fetchone()[0] or 0
    cursor.close()
    conn.close()
    return total


def get_filter_revenue():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT filter_used, SUM(amount)
        FROM payments
        WHERE status='SUCCESS'
        GROUP BY filter_used
        ORDER BY SUM(amount) DESC
    """)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data


def get_all_payments():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT users.username, payments.amount, payments.filter_used, payments.payment_time
        FROM payments
        JOIN users ON payments.user_id = users.id
        ORDER BY payments.payment_time DESC
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_payments_by_user(user_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    if user_id:
        cursor.execute("""
            SELECT users.username, payments.amount, payments.filter_used, payments.payment_time
            FROM payments
            JOIN users ON payments.user_id = users.id
            WHERE users.id=%s
            ORDER BY payments.payment_time DESC
        """, (user_id,))
    else:
        cursor.execute("""
            SELECT users.username, payments.amount, payments.filter_used, payments.payment_time
            FROM payments
            JOIN users ON payments.user_id = users.id
            ORDER BY payments.payment_time DESC
        """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def delete_user(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
    conn.commit()
    cursor.close()
    conn.close()

    # Delete user folder
    folder = f"user_data/{user_id}"
    shutil.rmtree(folder, ignore_errors=True)


def main_dashboard():
    st.markdown("""
<style>
/* Custom Selectbox Styling */
label { color: white !important; font-size: 16px !important; font-weight: 600 !important; }
div[data-baseweb="select"] > div { background-color: #008eaa !important; border-radius: 8px !important; border: 2px solid #005f73 !important; }
div[data-baseweb="select"] span { color: white !important; font-weight: 600 !important; }
ul { background-color: #008eaa !important; }
li { color: white !important; font-weight: 500 !important; }
li:hover { background-color: #005f73 !important; }
</style>
""", unsafe_allow_html=True)

    col1, col2 = st.columns([9, 1])
    with col2:
        if st.button(" Logout", key="logout_btn"):
            st.session_state.clear()
            st.session_state.page = "login"
            st.rerun()

    st.title(" Admin Dashboard")

    # Overview Metrics
    total_revenue = get_total_revenue()
    users = load_all_users()

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("## Revenue Overview")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
            <div class="metric-container">
                <div class="metric-value">₹{total_revenue}</div>
                <div class="metric-label"> Total Revenue</div>
            </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
            <div class="metric-container">
                <div class="metric-value">{len(users)}</div>
                <div class="metric-label">👥 Total Users</div>
            </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
            <div class="metric-container">
                <div class="metric-value">9</div>
                <div class="metric-label"> Total Filters</div>
            </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Revenue by Filter
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("##  Revenue by Filter")
    filter_data = get_filter_revenue()
    df_filters = pd.DataFrame(filter_data, columns=["Filter", "Revenue (₹)"])
    st.dataframe(df_filters, width='stretch')
    st.markdown('</div>', unsafe_allow_html=True)

    # User Management
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("##  User Management")
    st.markdown("Click on a user to view their details.")

    st.markdown("### 👥 Select User")
    user_map = {f"{u[1]} ({u[2]})": u[0] for u in users}

    selected_user = st.selectbox(
        "Choose a user",
        ["-- Select User --"] + list(user_map.keys())
    )

    if selected_user != "-- Select User --":
        st.session_state.selected_user = user_map[selected_user]
        st.session_state.view = "user_details"
        st.rerun()

    # Payment History
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("## 🧾 Payment History")
    payment_user = st.selectbox(
        "Select User (optional)",
        ["All Users"] + list(user_map.keys()),
        key="payment_user_filter"
    )

    if payment_user == "All Users":
        payments = get_payments_by_user()
    else:
        payments = get_payments_by_user(user_map[payment_user])

    df_payments = pd.DataFrame(
        payments,
        columns=["User", "Amount (₹)", "Filter", "Date"]
    )
    st.dataframe(df_payments, width='stretch')
    st.markdown('</div>', unsafe_allow_html=True)


def user_details_page():
    def get_base64_of_bin_file(bin_file):
        try:
            with open(bin_file, 'rb') as f:
                data = f.read()
            return base64.b64encode(data).decode()
        except FileNotFoundError:
            st.error(f"Background image file '{bin_file}' not found.")
            st.stop()

    user_id = st.session_state.selected_user

    if st.button("Back to Dashboard", key="back_btn", help="Return to main dashboard"):
        st.session_state.view = "dashboard"
        if "selected_user" in st.session_state:
            del st.session_state.selected_user
        st.rerun()

    st.title("👤 User Details")

    info, images = load_user_details(user_id)

    if info:
        username, email, gender, mobile, location = info
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("### 📋 User Information")
        db_image = fetch_profile_image(user_id)

        if db_image:
            img_to_show = db_image
        else:
            img_to_show = get_base64_of_bin_file("Asserts/profile logo.png")

        st.markdown(f"""
        <div style="display:flex; justify-content:center; margin-top:20px;">
            <img src="data:image/png;base64,{img_to_show}"
                 style="
                    width:220px;
                    height:220px;
                    border-radius:50%;
                    object-fit:cover;
                    border:6px solid #008eaa;
                    box-shadow: 0 0 18px rgba(0,0,0,0.4);
                    margin-bottom:4rem;
                 ">
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f'<p class="user-details-text"><b> Username:</b> {username}</p>', unsafe_allow_html=True)
            st.markdown(f'<p class="user-details-text"><b> Email:</b> {email}</p>', unsafe_allow_html=True)
            st.markdown(f'<p class="user-details-text"><b> Gender:</b> {gender}</p>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<p class="user-details-text"><b> Mobile:</b> {mobile}</p>', unsafe_allow_html=True)
            st.markdown(f'<p class="user-details-text"><b> Location:</b> {location}</p>', unsafe_allow_html=True)

        user_paid = get_user_revenue(user_id)
        st.success(f" Total Paid by this User: ₹{user_paid}")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("### User Statistics")
    total_images = len(images)
    st.markdown(f'<p class="user-details-text"><b> Total Images Converted:</b> {total_images}</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("### Conversion History")

    if len(images) == 0:
        st.info("No images uploaded by this user yet.")
    else:
        cols = st.columns(3)
        for i, img in enumerate(images):
            original_blob, converted_blob, filter_used, created_at = img
            with cols[i % 3]:
                image = Image.open(io.BytesIO(converted_blob))
                img_base64 = pil_to_base64(image)
                st.markdown(f"""
                <div style="text-align:center;">
                    <img src="data:image/png;base64,{img_base64}"
                         style="
                            width:250px;
                            height:250px;
                            object-fit:cover;
                            border-radius:12px;
                            border:4px solid #008eaa;
                            box-shadow: 0 0 12px rgba(0,0,0,0.4);
                         ">
                    <p style="color:white; font-size:14px; margin-top:8px;">
                        {filter_used}<br>{created_at}
                    </p>
                </div>
                """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    if st.button(" Delete This User", type="primary"):
        delete_user(user_id)
        st.success("User deleted successfully!")
        st.session_state.view = "dashboard"
        if "selected_user" in st.session_state:
            del st.session_state.selected_user
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)


def admin_page():
    def get_base64_of_bin_file(bin_file):
        try:
            with open(bin_file, 'rb') as f:
                data = f.read()
            return base64.b64encode(data).decode()
        except FileNotFoundError:
            st.error(f"Background image file '{bin_file}' not found.")
            st.stop()

    img_path = os.path.join("Asserts", "de.png")  # Updated for cross-platform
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

    # ----------- PROTECT PAGE --------------
    if "is_admin" not in st.session_state or st.session_state.is_admin != True:
        st.error("You must be logged in as Admin to access this page.")
        return

    # Initialize view if not set
    if "view" not in st.session_state:
        st.session_state.view = "dashboard"

    if st.session_state.view == "dashboard":
        main_dashboard()
    elif st.session_state.view == "user_details":
        user_details_page()


if __name__ == "__main__":
    admin_page()
