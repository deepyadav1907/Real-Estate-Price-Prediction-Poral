import streamlit as st


def show_profile():

    st.title("👤 My Profile")

    user = st.session_state.user

    st.write(f"**Username:** {user['username']}")

    st.write(f"**Email:** {user['email']}")

    st.write(f"**Role:** {user['role']}")

    st.write("")

    if st.button(
        "⬅ Back",
        use_container_width=True
    ):

        st.session_state.page = "user_dashboard"

        st.rerun()