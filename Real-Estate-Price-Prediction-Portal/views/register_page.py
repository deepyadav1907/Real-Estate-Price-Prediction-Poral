import streamlit as st

from authentication.register import register


def show_register_page():

    # ==========================================
    # REGISTER PAGE
    # ==========================================

    left, center, right = st.columns([1, 2, 1])


    with center:

        st.title("📝 Create Account")

        st.caption(
            "Join Real Estate Prediction Portal"
        )


        st.divider()


        username = st.text_input(
            "Username",
            placeholder="Enter username"
        )


        email = st.text_input(
            "Email",
            placeholder="Enter email address"
        )


        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter password"
        )


        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Re-enter password"
        )


        st.write("")


        register_button = st.button(
            "Register",
            use_container_width=True
        )


        if register_button:


            username = username.strip()

            email = email.strip()



            if (
                not username
                or not email
                or not password
                or not confirm_password
            ):


                st.error(
                    "Please fill all fields."
                )


            elif password != confirm_password:


                st.error(
                    "Passwords do not match."
                )


            elif len(password) < 6:


                st.error(
                    "Password must be at least 6 characters."
                )


            else:


                success = register(
                    username,
                    email,
                    password
                )


                if success:


                    st.success(
                        "Registration Successful!"
                    )


                    st.info(
                        "Please login with your account."
                    )


                    st.session_state.page = "login"

                    st.rerun()



                else:


                    st.error(
                        "Username or Email already exists."
                    )



        st.write("")


        if st.button(
            "Back to Login",
            use_container_width=True
        ):


            st.session_state.page = "login"

            st.rerun()