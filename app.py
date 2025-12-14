import streamlit as st
import login_handler
from pages import cyber_dashboard, data_dashboard, it_dashboard

if 'page' in st.session_state:
    current_title = st.session_state['page']
else:
    current_title = "Multi-Domain Platform"

st.set_page_config(page_title=current_title, layout="wide")

# --- SESSION STATE SETUP ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'role' not in st.session_state:
    st.session_state['role'] = None
if 'page' not in st.session_state:
    st.session_state['page'] = 'Cyber Dashboard'

# ----------------------------------------------------
# Main Rendering Logic
# ----------------------------------------------------

if st.session_state['logged_in']:
    st.sidebar.title("Multi-Domain Platform")

    pages = {
        'Cyber Dashboard': cyber_dashboard.render,
        'Data Dashboard': data_dashboard.render,
        'IT Dashboard': it_dashboard.render,
    }

    # Sidebar Navigation
    try:
        current_page_display = st.sidebar.radio(
            "Navigation",
            list(pages.keys()),
            index=list(pages.keys()).index(st.session_state['page'])
        )
    except ValueError:
        st.session_state['page'] = 'Cyber Dashboard'
        current_page_display = 'Cyber Dashboard'

    st.session_state['page'] = current_page_display

    if st.sidebar.button("Logout"):
        st.session_state['logged_in'] = False
        st.session_state['role'] = None
        st.rerun()

    pages[st.session_state['page']]()

else:
    login_handler.render_login_page()