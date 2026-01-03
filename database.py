import mysql.connector
import bcrypt

# ---------------- DB CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="yamini05",
        database="cartoonify_db"
    )

# ---------------- ADD USER ----------------
def add_user(username, email, gender, mobile, location, password):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE username=%s OR email=%s",
            (username, email)
        )
        if cursor.fetchone():
            return "exists"

        hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

        cursor.execute(
            """
            INSERT INTO users (username, email, gender, mobile, location, password)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (username, email, gender, mobile, location, hashed_password)
        )

        conn.commit()
        return "success"

    except Exception as e:
        print("DB Error:", e)
        return "error"

    finally:
        cursor.close()
        conn.close()

# ---------------- VERIFY USER ----------------
def verify_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE username=%s", (username,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if row:
        return bcrypt.checkpw(password.encode(), row[0].encode())
    return False

# ---------------- AUTHENTICATE USER ----------------
def authenticate_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, username, email, gender, mobile, location, password
        FROM users WHERE username=%s
        """,
        (username,)
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if user and bcrypt.checkpw(password.encode(), user[6].encode()):
        return user
    return None

# ==================================================
# =============== IMAGE HISTORY ====================
# ==================================================
def fetch_user_images_blob(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT image_blob, filter_used, created_at
        FROM user_images
        WHERE user_id=%s
        ORDER BY created_at DESC
        """,
        (user_id,)
    )

    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data

# ---------------- SAVE USER IMAGE ----------------
def save_user_image_blob(user_id, image_bytes, filter_used):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO user_images (user_id, image_blob, filter_used)
        VALUES (%s, %s, %s)
        """,
        (user_id, image_bytes, filter_used)
    )

    conn.commit()
    cursor.close()
    conn.close()

# ==================================================
# =============== PROFILE IMAGE ====================
# ==================================================
def fetch_profile_image(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT profile_image FROM users WHERE id=%s",
        (user_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if row and row[0]:
        return row[0]
    return None

def save_profile_image(user_id, image_bytes):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET profile_image=%s WHERE id=%s",
        (image_bytes, user_id)
    )

    conn.commit()
    cursor.close()
    conn.close()

# ==================================================
# ================= PAYMENTS =======================
# ==================================================
def save_payment(user_id, amount, filter_used):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO payments (user_id, amount, filter_used)
        VALUES (%s, %s, %s)
        """,
        (user_id, amount, filter_used)
    )

    conn.commit()
    cursor.close()
    conn.close()
