import streamlit as st
from database import db


def render_login_page():
    st.title("Login to the Multi-Domain Intelligence Platform")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        st.info("""
                **Credential Requirements:**
                * **Username:** 4 to 15 characters.
                * **Password:** At least 8 characters.
                * **Complexity:** Must contain 1 digit (0-9) and 1 symbol (!@#$%^&*).
                """)
        submitted = st.form_submit_button("Login")

    if submitted:
        #Validate
        success, result_or_role = db.simulate_login(username, password)

        #Update State
        if success:
            st.session_state['logged_in'] = True
            st.session_state['role'] = result_or_role
            st.session_state['page'] = 'Cyber Dashboard'
            st.success("Login successful! Redirecting...")
            st.rerun()
        else:
            st.error(f"Login Failed: {result_or_role}")