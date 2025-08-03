# app.py (Revised for Session State)

import streamlit as st
from modules.auth import authenticate_user # Call this to display login form/logout button
from modules.database import DatabaseManager
from modules.technician_view import show_technician_view
from modules.engineer_view import show_engineer_view

st.set_page_config(layout="wide")

@st.cache_resource
def get_db_manager():
    return DatabaseManager()

db_manager = get_db_manager()

# Call authenticate_user to manage the login/logout form in the sidebar
# It will update st.session_state based on user interaction
authenticate_user()

# Now, check the authentication status directly from st.session_state
if st.session_state['authenticated']:
    if st.session_state['username'] == "technician":
        show_technician_view(db_manager)
    elif st.session_state['username'] == "engineer":
        show_engineer_view(db_manager)
    else:
        st.error("Unknown user role.")
else:
    # This block is entered if st.session_state['authenticated'] is False
    # The login form is already handled by authenticate_user() in the sidebar.
    # You might want to add a main area message for unauthenticated users here.
    st.write("Please log in to access the application features.")
    # Or, you can make this more specific if there was a recent failed attempt:
    # if st.session_state.get('last_login_failed'):
    #     st.error("Authentication failed. Please try again.")