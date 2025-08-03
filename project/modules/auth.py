# modules/auth.py (Revised with st.rerun())

import streamlit as st
from config import AUTH_CONFIG

def authenticate_user():
    # Initialize session state variables if they don't exist
    if 'authenticated' not in st.session_state:
        st.session_state['authenticated'] = False
    if 'username' not in st.session_state:
        st.session_state['username'] = None
    if 'name' not in st.session_state:
        st.session_state['name'] = None

    # Only show login form if not authenticated
    if not st.session_state['authenticated']:
        st.sidebar.title("Login")

        username_input = st.sidebar.text_input("Username", key="login_username_input")
        password_input = st.sidebar.text_input("Password", type="password", key="login_password_input")

        if st.sidebar.button("Log In", key="login_button"):
            login_successful = False
            for user_key, user_data in AUTH_CONFIG['credentials']['usernames'].items():
                if username_input == user_key and password_input == user_data['password']:
                    st.session_state['authenticated'] = True
                    st.session_state['username'] = user_key
                    st.session_state['name'] = user_data['name']
                    login_successful = True
                    st.sidebar.success(f'Welcome, {st.session_state["name"]}!')
                    st.rerun()
                    break

            if not login_successful:
                st.sidebar.error('Username/password is incorrect')
                st.session_state['authenticated'] = False

    else:
        # User is authenticated, display logout and welcome message
        st.sidebar.success(f'Welcome, {st.session_state["name"]}!')
        if st.sidebar.button("Logout", key="logout_button"):
            st.session_state['authenticated'] = False
            st.session_state['username'] = None
            st.session_state['name'] = None
            st.rerun()