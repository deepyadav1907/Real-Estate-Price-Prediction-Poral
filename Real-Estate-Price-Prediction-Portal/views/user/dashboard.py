import streamlit as st
import pandas as pd

from model.predict import predict_house_price

from database.prediction_db import (
    save_prediction,
    get_user_predictions,
    get_total_user_predictions,
    get_average_user_price,
    get_highest_user_price,
    get_lowest_user_price,
    search_user_predictions,
    add_favorite,
    remove_favorite,
    get_user_favorites,
    check_favorite,
    delete_user_prediction
)

from authentication.logout import logout
from views.user.property_report import show_property_report


# ==========================================================
# PRICE FORMATTER
# ==========================================================

def format_price(price):

    try:

        price = float(price)

        if price >= 10000000:

            return f"₹ {price / 10000000:.2f} Cr"

        elif price >= 100000:

            return f"₹ {price / 100000:.2f} Lakh"

        else:

            return f"₹ {price:,.0f}"

    except (ValueError, TypeError):

        return "₹ 0"


# ==========================================================
# USER DASHBOARD
# ==========================================================

def show_dashboard():

    # ======================================================
    # SIDEBAR
    # ======================================================

    st.sidebar.title(
        "🏠 Real Estate Portal"
    )

    st.sidebar.write(
        f"👤 {st.session_state.user['username']}"
    )

    st.sidebar.write(
        "Role: User"
    )

    st.sidebar.divider()

    menu = st.sidebar.radio(
        "Menu",
        [
            "🏠 Predict Price",
            "📜 My Predictions",
            "⭐ Favorites",
            "📊 Property Market Report",
            "👤 Profile"
        ],
        key="user_dashboard_menu"
    )

    st.sidebar.divider()

    if st.sidebar.button(
        "🚪 Logout",
        use_container_width=True,
        key="user_logout_button"
    ):

        logout()


    # ======================================================
    # PREDICT PRICE
    # ======================================================

    if menu == "🏠 Predict Price":

        st.title(
            "🏠 Real Estate Price Prediction"
        )

        st.write(
            f"Welcome **{st.session_state.user['username']}**"
        )

        st.divider()

        col1, col2 = st.columns(2)


        # ==================================================
        # BASIC DETAILS
        # ==================================================

        with col1:

            area = st.number_input(
                "Area (SqFt)",
                min_value=300,
                max_value=10000,
                value=None,
                placeholder="Example: 1200"
            )

            bhk = st.number_input(
                "BHK",
                min_value=1,
                max_value=10,
                value=None,
                placeholder="Example: 2"
            )

            bathrooms = st.number_input(
                "Bathrooms",
                min_value=1,
                max_value=10,
                value=None,
                placeholder="Example: 2"
            )

            property_age = st.number_input(
                "Property Age",
                min_value=0,
                max_value=100,
                value=None,
                placeholder="Example: 5"
            )

            balcony = st.number_input(
                "Balcony",
                min_value=0,
                max_value=5,
                value=None,
                placeholder="Example: 2"
            )

            parking = st.number_input(
                "Parking",
                min_value=0,
                max_value=5,
                value=None,
                placeholder="Example: 1"
            )


        # ==================================================
        # LOCATION DETAILS
        # ==================================================

        with col2:

            city_localities = {

                "Ahmedabad": [
                    "Satellite",
                    "Vastrapur",
                    "Maninagar",
                    "Bodakdev",
                    "SG Highway",
                    "Chandkheda"
                ],

                "Mumbai": [
                    "Andheri",
                    "Bandra",
                    "Powai",
                    "Borivali",
                    "Dadar"
                ],

                "Delhi": [
                    "Dwarka",
                    "Rohini",
                    "Saket",
                    "Noida",
                    "Greater Kailash"
                ],

                "Bengaluru": [
                    "Whitefield",
                    "Koramangala",
                    "Electronic City",
                    "Indiranagar",
                    "Marathahalli"
                ],

                "Pune": [
                    "Hinjewadi",
                    "Baner",
                    "Kharadi",
                    "Wakad",
                    "Viman Nagar"
                ],

                "Hyderabad": [
                    "Gachibowli",
                    "Madhapur",
                    "Kondapur",
                    "Hitech City"
                ]

            }

            city = st.selectbox(
                "City",
                list(city_localities.keys()),
                index=None,
                placeholder="Example: Ahmedabad"
            )

            if city:

                locality = st.selectbox(
                    "Locality",
                    city_localities[city],
                    index=None,
                    placeholder="Example: Satellite"
                )

            else:

                locality = None


            property_type = st.selectbox(
                "Property Type",
                [
                    "Apartment",
                    "Villa",
                    "Independent House",
                    "Penthouse"
                ],
                index=None,
                placeholder="Example: Apartment"
            )


            if property_type in [
                "Apartment",
                "Penthouse"
            ]:

                floor_no = st.number_input(
                    "Floor No",
                    min_value=0,
                    max_value=60,
                    value=None,
                    placeholder="Example: 10"
                )

            else:

                floor_no = st.number_input(
                    "Floor No",
                    min_value=0,
                    max_value=3,
                    value=None,
                    placeholder="Example: 1"
                )


        st.divider()


        # ==================================================
        # EXTRA DETAILS
        # ==================================================

        furnishing = st.selectbox(
            "Furnishing",
            [
                "Unfurnished",
                "Semi-Furnished",
                "Furnished"
            ],
            index=None,
            placeholder="Example: Furnished"
        )


        facing = st.selectbox(
            "Facing",
            [
                "East",
                "West",
                "North",
                "South"
            ],
            index=None,
            placeholder="Example: East"
        )


        gated = st.selectbox(
            "Gated Community",
            [
                "Yes",
                "No"
            ],
            index=None,
            placeholder="Example: Yes"
        )


        if property_type in [
            "Apartment",
            "Penthouse"
        ]:

            lift = st.selectbox(
                "Lift",
                [
                    "Yes",
                    "No"
                ],
                index=None,
                placeholder="Example: Yes"
            )

        else:

            lift = "No"


        st.divider()


        # ==================================================
        # PREDICT BUTTON
        # ==================================================

        predict = st.button(
            "🔍 Predict Price",
            type="primary",
            use_container_width=True,
            key="predict_price_button"
        )


        if predict:

            if (
                area is None
                or bhk is None
                or bathrooms is None
                or property_age is None
                or balcony is None
                or parking is None
                or city is None
                or locality is None
                or property_type is None
                or floor_no is None
                or furnishing is None
                or facing is None
                or gated is None
                or lift is None
            ):

                st.warning(
                    "⚠️ Please fill all property details."
                )

                return


            with st.spinner(
                "Predicting Price..."
            ):

                price = predict_house_price(
                    area_sqft=area,
                    bhk=bhk,
                    bathrooms=bathrooms,
                    locality=locality,
                    city=city,
                    property_type=property_type,
                    property_age=property_age,
                    floor_no=floor_no,
                    furnishing_status=furnishing,
                    parking=parking,
                    facing=facing,
                    gated_community=gated,
                    lift=lift,
                    balcony=balcony
                )


            save_prediction(
                user_id=st.session_state.user["id"],
                area=area,
                bedrooms=bhk,
                bathrooms=bathrooms,
                location=f"{locality}, {city}",
                predicted_price=price
            )


            st.success(
                "✅ Prediction Successful"
            )


            st.metric(
                "🏠 Estimated Property Price",
                format_price(price)
            )


            # ==================================================
            # PRICE CATEGORY
            # ==================================================

            if price < 5000000:

                category = "💰 Budget Property"

            elif price < 15000000:

                category = "🏡 Premium Property"

            else:

                category = "🏰 Luxury Property"


            st.info(category)

            st.divider()


            # ==================================================
            # PROPERTY SUMMARY
            # ==================================================

            st.subheader(
                "🏠 Property Summary"
            )

            c1, c2 = st.columns(2)


            with c1:

                st.write(
                    f"**Area:** {area} SqFt"
                )

                st.write(
                    f"**BHK:** {bhk}"
                )

                st.write(
                    f"**Bathrooms:** {bathrooms}"
                )

                st.write(
                    f"**Floor:** {floor_no}"
                )

                st.write(
                    f"**Parking:** {parking}"
                )

                st.write(
                    f"**Balcony:** {balcony}"
                )


            with c2:

                st.write(
                    f"**City:** {city}"
                )

                st.write(
                    f"**Locality:** {locality}"
                )

                st.write(
                    f"**Property Type:** {property_type}"
                )

                st.write(
                    f"**Furnishing:** {furnishing}"
                )

                st.write(
                    f"**Lift:** {lift}"
                )

                st.write(
                    f"**Gated:** {gated}"
                )


    # ======================================================
    # MY PREDICTIONS
    # ======================================================

    elif menu == "📜 My Predictions":

        st.title(
            "📜 My Prediction History"
        )

        st.write(
            "View, search, favorite and delete your predictions."
        )

        user_id = st.session_state.user["id"]


        # ==================================================
        # STATISTICS
        # ==================================================

        total = get_total_user_predictions(
            user_id
        )

        avg_price = get_average_user_price(
            user_id
        )

        high_price = get_highest_user_price(
            user_id
        )

        low_price = get_lowest_user_price(
            user_id
        )


        c1, c2, c3, c4 = st.columns(4)


        with c1:

            st.metric(
                "📊 Total",
                total
            )


        with c2:

            st.metric(
                "💰 Average",
                format_price(avg_price)
            )


        with c3:

            st.metric(
                "⬆ Highest",
                format_price(high_price)
            )


        with c4:

            st.metric(
                "⬇ Lowest",
                format_price(low_price)
            )


        st.divider()


        # ==================================================
        # SEARCH
        # ==================================================

        search = st.text_input(
            "🔍 Search Location",
            placeholder="Example: Ahmedabad, Satellite, Mumbai...",
            key="prediction_history_search"
        )


        if search.strip():

            history = search_user_predictions(
                user_id,
                search.strip()
            )

        else:

            history = get_user_predictions(
                user_id
            )


        # ==================================================
        # PREDICTION TABLE
        # ==================================================

        if history:

            st.subheader(
                "📋 Prediction History"
            )

            table_data = []

            for row in history:

                prediction_id = row[0]

                favorite_status = check_favorite(
                    user_id,
                    prediction_id
                )

                table_data.append(
                    {
                        "ID": prediction_id,
                        "Location": row[5],
                        "Area (SqFt)": row[2],
                        "BHK": row[3],
                        "Bathrooms": row[4],
                        "Predicted Price": format_price(row[6]),
                        "Date": row[7],
                        "Favorite": "⭐ Yes"
                        if favorite_status
                        else "—"
                    }
                )


            history_df = pd.DataFrame(
                table_data
            )


            st.dataframe(
                history_df,
                use_container_width=True,
                hide_index=True
            )


            st.divider()


            # ==================================================
            # ACTION AREA
            # ==================================================

            st.subheader(
                "⚙️ Prediction Actions"
            )


            prediction_options = {}

            for row in history:

                prediction_id = row[0]

                location = row[5]

                price = format_price(row[6])

                date = row[7]

                label = (
                    f"#{prediction_id} | "
                    f"{location} | "
                    f"{price} | "
                    f"{date}"
                )

                prediction_options[label] = prediction_id


            selected_prediction = st.selectbox(
                "Select Prediction",
                list(prediction_options.keys()),
                key="selected_prediction_action"
            )


            selected_prediction_id = prediction_options[
                selected_prediction
            ]


            action_col1, action_col2 = st.columns(2)


            # ==================================================
            # FAVORITE ACTION
            # ==================================================

            with action_col1:

                if check_favorite(
                    user_id,
                    selected_prediction_id
                ):

                    if st.button(
                        "❌ Remove Favorite",
                        use_container_width=True,
                        key=f"remove_selected_favorite_{selected_prediction_id}"
                    ):

                        result = remove_favorite(
                            user_id,
                            selected_prediction_id
                        )

                        if result:

                            st.success(
                                "✅ Removed from Favorites."
                            )

                            st.rerun()

                        else:

                            st.warning(
                                "Favorite was not found."
                            )

                else:

                    if st.button(
                        "⭐ Add to Favorites",
                        use_container_width=True,
                        key=f"add_selected_favorite_{selected_prediction_id}"
                    ):

                        result = add_favorite(
                            user_id,
                            selected_prediction_id
                        )

                        if result:

                            st.success(
                                "⭐ Added to Favorites."
                            )

                            st.rerun()

                        else:

                            st.warning(
                                "Unable to add this prediction to favorites."
                            )


            # ==================================================
            # DELETE ACTION
            # ==================================================

            with action_col2:

                delete_confirm = st.checkbox(
                    "Confirm delete",
                    key=f"confirm_delete_{selected_prediction_id}"
                )


                if st.button(
                    "🗑️ Delete Prediction",
                    type="primary",
                    use_container_width=True,
                    key=f"delete_prediction_{selected_prediction_id}"
                ):

                    if not delete_confirm:

                        st.warning(
                            "⚠️ Please confirm before deleting."
                        )

                    else:

                        deleted = delete_user_prediction(
                            user_id,
                            selected_prediction_id
                        )

                        if deleted:

                            st.success(
                                "✅ Prediction deleted successfully."
                            )

                            st.rerun()

                        else:

                            st.error(
                                "Unable to delete prediction."
                            )


        else:

            if search.strip():

                st.info(
                    "🔍 No predictions found for this location."
                )

            else:

                st.info(
                    "📭 No prediction history found."
                )


    # ======================================================
    # FAVORITES
    # ======================================================

    elif menu == "⭐ Favorites":

        st.title(
            "⭐ My Favorite Properties"
        )

        user_id = st.session_state.user["id"]

        favorites = get_user_favorites(
            user_id
        )


        if favorites:

            favorite_data = []

            for row in favorites:

                favorite_data.append(
                    {
                        "ID": row[0],
                        "Location": row[4],
                        "Area (SqFt)": row[1],
                        "BHK": row[2],
                        "Bathrooms": row[3],
                        "Predicted Price": format_price(row[5]),
                        "Date": row[6]
                    }
                )


            favorites_df = pd.DataFrame(
                favorite_data
            )


            st.dataframe(
                favorites_df,
                use_container_width=True,
                hide_index=True
            )


            st.divider()


            st.subheader(
                "⭐ Favorite Actions"
            )


            favorite_options = {}

            for row in favorites:

                prediction_id = row[0]

                label = (
                    f"#{prediction_id} | "
                    f"{row[4]} | "
                    f"{format_price(row[5])}"
                )

                favorite_options[label] = prediction_id


            selected_favorite = st.selectbox(
                "Select Favorite",
                list(favorite_options.keys()),
                key="selected_favorite"
            )


            selected_favorite_id = favorite_options[
                selected_favorite
            ]


            if st.button(
                "❌ Remove Selected Favorite",
                use_container_width=True,
                key=f"remove_favorite_page_{selected_favorite_id}"
            ):

                result = remove_favorite(
                    user_id,
                    selected_favorite_id
                )

                if result:

                    st.success(
                        "✅ Removed from Favorites."
                    )

                    st.rerun()

                else:

                    st.warning(
                        "Favorite was not found."
                    )


        else:

            st.info(
                "⭐ No favorite properties saved."
            )


    # ======================================================
    # PROPERTY MARKET REPORT
    # ======================================================

    elif menu == "📊 Property Market Report":

        show_property_report()


    # ======================================================
    # PROFILE
    # ======================================================

    elif menu == "👤 Profile":

        st.title(
            "👤 My Profile"
        )

        user = st.session_state.user

        user_id = user["id"]


        st.subheader(
            "Personal Information"
        )


        c1, c2 = st.columns(2)


        with c1:

            st.write(
                f"**Username:** {user['username']}"
            )

            st.write(
                f"**Email:** {user['email']}"
            )


        with c2:

            st.write(
                f"**Role:** {user['role']}"
            )

            st.write(
                "**Status:** Active"
            )


        st.divider()


        st.subheader(
            "📊 My Statistics"
        )


        total = get_total_user_predictions(
            user_id
        )

        avg_price = get_average_user_price(
            user_id
        )

        high_price = get_highest_user_price(
            user_id
        )

        low_price = get_lowest_user_price(
            user_id
        )


        c1, c2, c3, c4 = st.columns(4)


        with c1:

            st.metric(
                "Total Predictions",
                total
            )


        with c2:

            st.metric(
                "Average Price",
                format_price(avg_price)
            )


        with c3:

            st.metric(
                "Highest Price",
                format_price(high_price)
            )


        with c4:

            st.metric(
                "Lowest Price",
                format_price(low_price)
            )


        st.divider()


        st.success(
            "✅ Profile Dashboard Ready"
        )