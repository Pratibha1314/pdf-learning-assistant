"""
auth.py
-------
Handles the login screen. We use st.session_state to "remember" that a user
is logged in as they click around the app - without it, Streamlit would
forget everything and show the login form again on every interaction.
"""

import streamlit as st
from database import verify_user


def login_form():
    """Shows a login form if not logged in. Returns True once logged in."""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.username = None

    if st.session_state.logged_in:
        return True

    st.title("Login")
    st.caption("Demo account — username: student, password: password123")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Log In"):
        if username.strip() == "" or password.strip() == "":
            st.error("Please enter both a username and password.")
        elif verify_user(username, password):
            st.session_state.logged_in = True
            st.session_state.username = username
            st.rerun()
        else:
            st.error("Invalid username or password.")

    return False


def logout_button():
    if st.sidebar.button("Log Out"):
        st.session_state.logged_in = False
        st.session_state.username = None
        st.rerun()
