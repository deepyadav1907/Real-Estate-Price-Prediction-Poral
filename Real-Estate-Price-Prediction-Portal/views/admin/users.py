import streamlit as st
import pandas as pd

from database.user_db import (
    get_all_users,
    delete_user,
    add_admin
)


# ==========================================
# USERS PAGE
# ==========================================

def show_users_page():


    st.title(
        "👥 User Management"
    )


    st.caption(
        "Manage users and administrator accounts"
    )


    st.divider()



    # ======================================
    # Load Users
    # ======================================

    try:

        users = get_all_users()


        if users:

            df_users = pd.DataFrame(
                users,
                columns=[
                    "id",
                    "username",
                    "email",
                    "role"
                ]
            )

        else:

            df_users = pd.DataFrame()



    except Exception as e:


        st.error(
            f"Unable to load users: {e}"
        )

        return



    # ======================================
    # User Table
    # ======================================

    if not df_users.empty:


        st.subheader(
            "📋 All Users"
        )


        st.dataframe(
            df_users,
            use_container_width=True,
            hide_index=True
        )


        st.divider()



        # ==================================
        # Delete User
        # ==================================

        st.subheader(
            "🗑 Delete User"
        )


        selected_user = st.selectbox(
            "Select User",
            df_users["username"].tolist()
        )


        selected_row = df_users[
            df_users["username"]
            == selected_user
        ].iloc[0]



        if selected_row["role"] == "admin":


            st.warning(
                "🔒 Admin accounts cannot be deleted"
            )


        else:


            confirm = st.checkbox(
                "I confirm that I want to delete this user"
            )


            if confirm:


                if st.button(
                    "🗑 Delete User"
                ):


                    try:


                        result = delete_user(
                            selected_row["id"]
                        )


                        if result:


                            st.success(
                                "✅ User deleted successfully"
                            )

                            st.rerun()


                        else:


                            st.error(
                                "❌ User deletion failed"
                            )


                    except Exception as e:


                        st.error(
                            f"Delete error: {e}"
                        )


    else:


        st.info(
            "No users available"
        )



    st.divider()



    # ======================================
    # Add Admin
    # ======================================

    st.subheader(
        "👑 Add New Admin"
    )


    with st.form(
        "add_admin_form"
    ):


        username = st.text_input(
            "Username"
        )


        email = st.text_input(
            "Email"
        )


        password = st.text_input(
            "Password",
            type="password"
        )


        submit = st.form_submit_button(
            "➕ Add Admin"
        )



        if submit:


            if (
                username
                and email
                and password
            ):


                try:


                    result = add_admin(
                        username,
                        email,
                        password
                    )


                    if result:


                        st.success(
                            "✅ Admin added successfully"
                        )

                        st.rerun()


                    else:


                        st.error(
                            "❌ Admin already exists"
                        )


                except Exception as e:


                    st.error(
                        f"Admin error: {e}"
                    )
            else:
                st.warning(
                    "⚠️ Fill all fields"
                )