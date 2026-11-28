import hmac
import os

import streamlit as st


def get_access_password():
    value = os.getenv("APP_ACCESS_PASSWORD", "").strip()
    if not value:
        try:
            value = str(st.secrets.get("APP_ACCESS_PASSWORD", "")).strip()
        except Exception:
            value = ""
    return value if len(value) >= 12 else None


def require_login():
    expected = get_access_password()
    if not expected:
        st.error("NexaRAG is locked because APP_ACCESS_PASSWORD is not configured. Set a password of at least 12 characters in your environment or Streamlit Secrets.")
        return False
    if st.session_state.get("authenticated"):
        return True
    st.title("🔐 NexaRAG Access")
    supplied = st.text_input("Access password", type="password")
    if st.button("Sign in", type="primary"):
        if hmac.compare_digest(supplied, expected):
            st.session_state.authenticated = True
            st.rerun()
        st.error("Invalid access password.")
    return False
