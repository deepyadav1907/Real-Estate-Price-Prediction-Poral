import streamlit as st
import pandas as pd
from pathlib import Path

from database.database import get_connection

from database.user_db import (
    get_all_users,
    get_total_users,
    add_admin,
    delete_user
)

from database.prediction_db import (
    get_latest_predictions
)

from views.admin.predictions import (
    show_predictions_page
)

from authentication.logout import logout


# ============================================================
# PROJECT PATH
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]


# ============================================================
# DATASET PATH
# ============================================================

DATASET_PATH = (
    BASE_DIR
    / "dataset"
    / "house_prices_india.csv"
)


# ============================================================
# PRICE FORMATTER
# ============================================================

def format_price(price):

    try:

        price = float(price)

        if price >= 10000000:

            return (
                f"₹ {price / 10000000:.2f} Cr"
            )

        elif price >= 100000:

            return (
                f"₹ {price / 100000:.2f} Lakh"
            )

        else:

            return (
                f"₹ {price:,.0f}"
            )

    except (ValueError, TypeError):

        return "₹ 0"


# ============================================================
# DATABASE TABLE COUNT
# ============================================================

def get_table_count(table_name):

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            f"SELECT COUNT(*) FROM {table_name}"
        )

        result = cursor.fetchone()

        conn.close()

        if result:

            return result[0]

        return 0

    except Exception:

        return 0


# ============================================================
# GET AVERAGE PREDICTION PRICE
# ============================================================

def get_average_prediction_price():

    try:

        data = get_latest_predictions()

        if not data:

            return 0

        df = pd.DataFrame(
            data,
            columns=[
                "id",
                "username",
                "area",
                "location",
                "predicted_price",
                "bedrooms",
                "bathrooms"
            ]
        )

        df["predicted_price"] = pd.to_numeric(
            df["predicted_price"],
            errors="coerce"
        )

        df = df.dropna(
            subset=["predicted_price"]
        )

        if df.empty:

            return 0

        return df["predicted_price"].mean()

    except Exception:

        return 0


# ============================================================
# DASHBOARD STATISTICS
# ============================================================

def get_dashboard_statistics():

    total_users = get_total_users()

    total_predictions = get_table_count(
        "predictions"
    )

    total_favorites = get_table_count(
        "favorites"
    )

    average_price = (
        get_average_prediction_price()
    )

    return (
        total_users,
        total_predictions,
        total_favorites,
        average_price
    )


# ============================================================
# DASHBOARD HOME
# ============================================================

def show_dashboard_home():

    st.title("🏠 Admin Dashboard")

    st.write(
        "Manage users, predictions and system analytics."
    )

    st.divider()

    (
        total_users,
        total_predictions,
        total_favorites,
        average_price
    ) = get_dashboard_statistics()

    # ========================================================
    # METRIC CARDS
    # ========================================================

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "👥 Total Users",
            total_users
        )

    with col2:

        st.metric(
            "🔮 Predictions",
            total_predictions
        )

    with col3:

        st.metric(
            "❤️ Favorites",
            total_favorites
        )

    with col4:

        st.metric(
            "💰 Average Price",
            format_price(average_price)
        )

    st.divider()

    # ========================================================
    # RECENT ACTIVITY
    # ========================================================

    st.subheader("🕒 Recent Activity")

    try:

        data = get_latest_predictions()

        if data:

            activity_df = pd.DataFrame(
                data,
                columns=[
                    "id",
                    "username",
                    "area",
                    "location",
                    "predicted_price",
                    "bedrooms",
                    "bathrooms"
                ]
            )

            activity_df = activity_df.head(10)

            activity_df[
                "predicted_price"
            ] = pd.to_numeric(
                activity_df["predicted_price"],
                errors="coerce"
            )

            activity_df[
                "Predicted Price"
            ] = (
                activity_df[
                    "predicted_price"
                ]
                .apply(format_price)
            )

            activity_df = activity_df[
                [
                    "username",
                    "location",
                    "bedrooms",
                    "bathrooms",
                    "Predicted Price"
                ]
            ]

            activity_df.columns = [
                "User",
                "Location",
                "Bedrooms",
                "Bathrooms",
                "Predicted Price"
            ]

            st.dataframe(
                activity_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No recent prediction activity available."
            )

    except Exception as e:

        st.warning(
            f"Unable to load recent activity: {e}"
        )


# ============================================================
# USER MANAGEMENT
# ============================================================

def show_user_management():

    st.title("👥 User Management")

    st.write(
        "Search, view and manage registered users."
    )

    st.divider()

    # ========================================================
    # GET USERS
    # ========================================================

    try:

        users = get_all_users()

        if users:

            users_df = pd.DataFrame(
                users,
                columns=[
                    "id",
                    "username",
                    "email",
                    "role"
                ]
            )

        else:

            users_df = pd.DataFrame(
                columns=[
                    "id",
                    "username",
                    "email",
                    "role"
                ]
            )

    except Exception as e:

        st.error(
            f"Unable to load users: {e}"
        )

        return

    # ========================================================
    # SEARCH USER
    # ========================================================

    search = st.text_input(
        "🔎 Search User",
        placeholder=(
            "Search by username or email..."
        ),
        key="admin_user_search"
    )

    filtered_users = users_df.copy()

    if search.strip():

        search_text = (
            search.strip().lower()
        )

        username_match = (
            filtered_users[
                "username"
            ]
            .astype(str)
            .str.lower()
            .str.contains(
                search_text,
                na=False
            )
        )

        email_match = (
            filtered_users[
                "email"
            ]
            .astype(str)
            .str.lower()
            .str.contains(
                search_text,
                na=False
            )
        )

        filtered_users = filtered_users[
            username_match
            | email_match
        ]

    # ========================================================
    # USER TABLE
    # ========================================================

    if filtered_users.empty:

        st.info(
            "No users found."
        )

    else:

        st.dataframe(
            filtered_users,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ========================================================
    # DELETE USER
    # ========================================================

    st.subheader("🗑️ Delete User")

    if filtered_users.empty:

        st.info(
            "No user available for deletion."
        )

    else:

        user_options = {}

        for _, row in filtered_users.iterrows():

            user_id = row["id"]

            username = row["username"]

            role = row["role"]

            label = (
                f"{username} "
                f"({role}) - ID {user_id}"
            )

            user_options[label] = user_id

        selected_user = st.selectbox(
            "Select User",
            list(user_options.keys()),
            key="admin_delete_user"
        )

        selected_user_id = (
            user_options[selected_user]
        )

        selected_row = filtered_users[
            filtered_users["id"]
            == selected_user_id
        ]

        selected_role = str(
            selected_row.iloc[0]["role"]
        ).lower()

        if selected_role == "admin":

            st.warning(
                "⚠️ Admin accounts cannot be deleted here."
            )

        else:

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this user.",
                key="admin_confirm_delete"
            )

            if st.button(
                "🗑️ Delete Selected User",
                type="primary",
                key="admin_delete_button"
            ):

                if not confirm_delete:

                    st.warning(
                        "Please confirm the deletion first."
                    )

                else:

                    result = delete_user(
                        selected_user_id
                    )

                    if result:

                        st.success(
                            "✅ User deleted successfully."
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Unable to delete user."
                        )

    st.divider()


# ============================================================
# ADD NEW ADMIN
# ============================================================

def show_add_admin():

    st.subheader("➕ Add New Admin")

    st.write(
        "Create a new administrator account."
    )

    with st.form(
        "add_admin_form",
        clear_on_submit=True
    ):

        admin_username = st.text_input(
            "Username",
            placeholder="Enter admin username",
            key="new_admin_username"
        )

        admin_email = st.text_input(
            "Email",
            placeholder="Enter admin email",
            key="new_admin_email"
        )

        admin_password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter admin password",
            key="new_admin_password"
        )

        admin_confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Confirm admin password",
            key="new_admin_confirm_password"
        )

        create_admin = st.form_submit_button(
            "➕ Create Admin",
            type="primary"
        )

        if create_admin:

            if not admin_username.strip():

                st.error(
                    "Username is required."
                )

            elif not admin_email.strip():

                st.error(
                    "Email is required."
                )

            elif not admin_password:

                st.error(
                    "Password is required."
                )

            elif len(admin_password) < 6:

                st.error(
                    "Password must contain at least 6 characters."
                )

            elif (
                admin_password
                != admin_confirm_password
            ):

                st.error(
                    "Passwords do not match."
                )

            else:

                try:

                    result = add_admin(
                        admin_username.strip(),
                        admin_email.strip(),
                        admin_password
                    )

                    if result:

                        st.success(
                            "✅ Admin account created successfully."
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Username or email already exists."
                        )

                except Exception as e:

                    st.error(
                        f"Unable to create admin: {e}"
                    )


# ============================================================
# MODEL INFORMATION
# ============================================================

def show_model_information():

    st.title("🤖 Model Information")

    st.write(
        "Performance information of the models "
        "trained on the current dataset."
    )

    st.divider()

    # ========================================================
    # SELECTED MODEL
    # ========================================================

    st.subheader("🏆 Selected Model")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Selected Algorithm",
            "Gradient Boosting"
        )

    with col2:

        st.metric(
            "Model File",
            "housing_model.pkl"
        )

    st.divider()

    # ========================================================
    # MODEL COMPARISON
    # ========================================================

    st.subheader("📊 Model Comparison")

    model_data = pd.DataFrame(
        {
            "Model": [
                "Gradient Boosting",
                "Extra Trees",
                "Random Forest"
            ],

            "R² Score": [
                0.999671,
                0.999218,
                0.999044
            ],

            "CV Score": [
                0.999579,
                0.999073,
                0.998755
            ],

            "MAE": [
                250159.231347,
                388334.820055,
                425919.319864
            ],

            "RMSE": [
                331956.302483,
                511616.385146,
                565822.751353
            ]
        }
    )

    display_model_data = model_data.copy()

    display_model_data[
        "R² Score"
    ] = display_model_data[
        "R² Score"
    ].apply(
        lambda value: f"{value:.4f}"
    )

    display_model_data[
        "CV Score"
    ] = display_model_data[
        "CV Score"
    ].apply(
        lambda value: f"{value:.4f}"
    )

    display_model_data[
        "MAE"
    ] = display_model_data[
        "MAE"
    ].apply(
        lambda value: f"₹ {value:,.2f}"
    )

    display_model_data[
        "RMSE"
    ] = display_model_data[
        "RMSE"
    ].apply(
        lambda value: f"₹ {value:,.2f}"
    )

    st.dataframe(
        display_model_data,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ========================================================
    # GRADIENT BOOSTING PERFORMANCE
    # ========================================================

    st.subheader(
        "📈 Gradient Boosting Performance"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "R² Score",
            "0.9997"
        )

    with col2:

        st.metric(
            "CV Score",
            "0.9996"
        )

    with col3:

        st.metric(
            "MAE",
            "₹ 2,50,159.23"
        )

    with col4:

        st.metric(
            "RMSE",
            "₹ 3,31,956.30"
        )

    st.success(
        "Gradient Boosting is the selected model because "
        "it achieved the highest R² score on the current dataset."
    )


# ============================================================
# DATASET INFORMATION
# ============================================================

def show_dataset_information():

    st.title("📂 Dataset Information")

    st.write(
        "Information and preview of the current dataset "
        "used by the prediction system."
    )

    st.divider()

    # ========================================================
    # CHECK DATASET
    # ========================================================

    if not DATASET_PATH.exists():

        st.warning(
            "Dataset file not found:\n"
            f"{DATASET_PATH}"
        )

        return

    # ========================================================
    # LOAD DATASET
    # ========================================================

    try:

        dataset_df = pd.read_csv(
            DATASET_PATH
        )

    except Exception as e:

        st.error(
            f"Unable to read dataset: {e}"
        )

        return

    # ========================================================
    # DATASET DETAILS
    # ========================================================

    total_records = len(
        dataset_df
    )

    total_columns = len(
        dataset_df.columns
    )

    training_samples = 7593

    testing_samples = 1899

    # ========================================================
    # TARGET VARIABLE
    # ========================================================

    target_candidates = [
        "Price",
        "price",
        "PRICE",
        "Target",
        "target",
        "Selling_Price",
        "Sale_Price"
    ]

    target_variable = "Not detected"

    for column in target_candidates:

        if column in dataset_df.columns:

            target_variable = column

            break

    # ========================================================
    # DATASET METRICS
    # ========================================================

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "📄 Records",
            f"{total_records:,}"
        )

    with col2:

        st.metric(
            "📊 Columns",
            total_columns
        )

    with col3:

        st.metric(
            "🎯 Target Variable",
            target_variable
        )

    col4, col5, col6 = st.columns(3)

    with col4:

        st.metric(
            "🧠 Training Samples",
            f"{training_samples:,}"
        )

    with col5:

        st.metric(
            "🧪 Testing Samples",
            f"{testing_samples:,}"
        )

    with col6:

        st.metric(
            "📁 Dataset",
            DATASET_PATH.name
        )

    st.divider()

    # ========================================================
    # DATASET PREVIEW
    # ========================================================

    st.subheader("👀 Dataset Preview")

    st.dataframe(
        dataset_df.head(10),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ========================================================
    # DATASET COLUMN INFORMATION
    # ========================================================

    st.subheader("📋 Dataset Columns")

    column_info = pd.DataFrame(
        {
            "Column": dataset_df.columns,

            "Data Type": [
                str(dtype)
                for dtype in dataset_df.dtypes
            ],

            "Non-Null Values": [
                int(
                    dataset_df[column]
                    .notna()
                    .sum()
                )
                for column in dataset_df.columns
            ]
        }
    )

    st.dataframe(
        column_info,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# ADMIN DASHBOARD
# ============================================================

def show_admin_dashboard():

    # ========================================================
    # SIDEBAR
    # ========================================================

    st.sidebar.title("🏠 Admin Panel")

    st.sidebar.write(
        "Real Estate Price Prediction"
    )

    # ========================================================
    # ADMIN USER INFORMATION
    # ========================================================

    if "user" in st.session_state:

        # IMPORTANT:
        # st.session_state.user is sqlite3.Row.
        # sqlite3.Row does not support .get()

        admin_username = (
            st.session_state.user["username"]
        )

        admin_role = (
            st.session_state.user["role"]
        )

        st.sidebar.write(
            f"👤 {admin_username}"
        )

        st.sidebar.caption(
            f"Role: {admin_role}"
        )

    st.sidebar.divider()

    # ========================================================
    # NAVIGATION
    # ========================================================

    page = st.sidebar.radio(
        "Navigation",
        [
            "📊 Dashboard",
            "👥 User Management",
            "📈 Prediction Analytics",
            "🤖 Model Information",
            "📂 Dataset Information"
        ],
        key="admin_dashboard_navigation"
    )

    st.sidebar.divider()

    st.sidebar.caption(
        "Admin Dashboard"
    )

    # ========================================================
    # LOGOUT
    # ========================================================

    if st.sidebar.button(
        "🚪 Logout",
        use_container_width=True,
        key="admin_logout_button"
    ):

        logout()

        st.stop()

    # ========================================================
    # PAGE ROUTING
    # ========================================================

    if page == "📊 Dashboard":

        show_dashboard_home()

    elif page == "👥 User Management":

        show_user_management()

        show_add_admin()

    elif page == "📈 Prediction Analytics":

        show_predictions_page()

    elif page == "🤖 Model Information":

        show_model_information()

    elif page == "📂 Dataset Information":

        show_dataset_information()

