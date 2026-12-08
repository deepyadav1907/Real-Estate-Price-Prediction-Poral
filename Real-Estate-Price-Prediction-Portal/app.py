import streamlit as st
from pathlib import Path

from views.login_page import show_login_page
from views.register_page import show_register_page
from views.user.dashboard import show_dashboard
from views.admin.dashboard import show_admin_dashboard
from views.user.property_report import show_property_report


# ==========================================
# Page Configuration
# ==========================================

st.set_page_config(
    page_title="Real Estate Price Prediction",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# Load CSS
# ==========================================

def load_css():

    css_file = Path("assets") / "style.css"

    if css_file.exists():

        with open(
            css_file,
            "r",
            encoding="utf-8"
        ) as css:

            st.markdown(
                f"""
                <style>
                {css.read()}
                </style>
                """,
                unsafe_allow_html=True
            )

    else:

        st.warning(
            "CSS file not found: assets/style.css"
        )


load_css()



# ==========================================
# Session State
# ==========================================

if "page" not in st.session_state:
    st.session_state.page = "login"


if "user" not in st.session_state:
    st.session_state.user = None



# ==========================================
# Guest User
# ==========================================

if st.session_state.user is None:


    st.sidebar.title(
        "🏠 Real Estate Portal"
    )

    st.sidebar.divider()


    pages = {
        "🔐 Login": "login",
        "📝 Register": "register"
    }


    page_index = (
        0
        if st.session_state.page == "login"
        else 1
    )


    selected = st.sidebar.radio(
        "Navigation",
        list(pages.keys()),
        index=page_index,
        key="guest_navigation"
    )


    selected_page = pages[selected]


    if selected_page != st.session_state.page:

        st.session_state.page = selected_page
        st.rerun()



    if st.session_state.page == "login":

        show_login_page()


    elif st.session_state.page == "register":

        show_register_page()



# ==========================================
# Logged In User
# ==========================================

else:


    # sqlite3.Row support

    user_role = st.session_state.user["role"]


    if user_role == "admin":

        show_admin_dashboard()


    else:

        show_dashboard()