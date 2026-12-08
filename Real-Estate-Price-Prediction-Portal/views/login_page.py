import streamlit as st

from authentication.login import login_user


def show_login_page():

    # ==========================================
    # Centered Page Header
    # ==========================================

    left, center, right = st.columns([1, 2, 1])


    with center:

        st.title("🏠 Real Estate")

        st.subheader(
            "Price Prediction System"
        )

        st.caption(
            "Welcome back! Please login to continue."
        )


    st.divider()


    # ==========================================
    # Login Form
    # ==========================================

    left, center, right = st.columns([1, 1.2, 1])


    with center:


        st.subheader(
            "🔐 Login"
        )


        username_or_email = st.text_input(
            "Username or Email",
            placeholder="Enter username or email",
            key="login_username_field"
        )


        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            key="login_password_field"
        )


        login = st.button(
            "Login",
            use_container_width=True
        )


        if login:


            if not username_or_email or not password:


                st.warning(
                    "Please enter username and password."
                )


            else:


                user = login_user(
                    username_or_email,
                    password
                )


                if user:


                    st.session_state.user = user


                    st.success(
                        "Login successful"
                    )


                    st.rerun()



                else:


                    st.error(
                        "Invalid username/email or password."
                    )



        st.write("")


        if st.button(
            "Create New Account",
            use_container_width=True
        ):


            st.session_state.page = "register"

            st.rerun()