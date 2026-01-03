import streamlit as st
import base64


def init_payment(
    user_id=None,
    amount=None,
    filter_used=None,
    button_label="Download",
    file_bytes=None,
    download_name="output.png"
):
    """
    Handles payment logic + enables download after payment
    """

    # ---------- SAFETY CHECK ----------
    if file_bytes is None:
        st.error("No file available for download.")
        return

    # ---------- PAYMENT UI ----------
    st.markdown("### 💳 Payment Required")

    if amount is not None:
        st.info(f"Amount to pay: ₹{amount}")

    # Fake payment button (replace with real gateway later)
    pay_now = st.button("Pay Now")

    if pay_now:
        # Store payment status
        st.session_state.payment_done = True

    # ---------- DOWNLOAD AFTER PAYMENT ----------
    if st.session_state.get("payment_done", False):
        st.success("Payment successful ✅")

        st.download_button(
            label=button_label,
            data=file_bytes,
            file_name=download_name,
            mime="image/png"
        )
