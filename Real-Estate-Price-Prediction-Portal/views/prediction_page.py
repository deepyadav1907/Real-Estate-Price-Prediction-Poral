import streamlit as st


def show_prediction_page():

    st.title("🏠 House Price Prediction")

    st.write(
        "Enter the property details below to predict the estimated house price."
    )

    st.divider()

    # =====================================================
    # Property Information
    # =====================================================

    st.subheader("🏡 Property Information")

    col1, col2 = st.columns(2)

    with col1:

        bedrooms = st.number_input(
            "Bedrooms",
            min_value=1,
            max_value=20,
            value=3
        )

        floors = st.selectbox(
            "Number of Floors",
            [1, 2, 3, 4, 5]
        )

        condition = st.slider(
            "Condition",
            1,
            5,
            3
        )

    with col2:

        bathrooms = st.number_input(
            "Bathrooms",
            min_value=1,
            max_value=20,
            value=2
        )

        grade = st.slider(
            "Grade",
            1,
            13,
            7
        )

    st.divider()

    # =====================================================
    # Area Information
    # =====================================================

    st.subheader("📐 Area Information")

    col1, col2 = st.columns(2)

    with col1:

        living_area = st.number_input(
            "Living Area (sq ft)",
            min_value=100,
            value=1500
        )

        area_without_basement = st.number_input(
            "Area Without Basement",
            min_value=0,
            value=1200
        )

        living_area_renov = st.number_input(
            "Living Area After Renovation",
            min_value=0,
            value=1500
        )

    with col2:

        lot_area = st.number_input(
            "Lot Area (sq ft)",
            min_value=100,
            value=2500
        )

        basement_area = st.number_input(
            "Basement Area",
            min_value=0,
            value=300
        )

        lot_area_renov = st.number_input(
            "Lot Area After Renovation",
            min_value=0,
            value=2500
        )

    st.divider()

    # =====================================================
    # Location Information
    # =====================================================

    st.subheader("📍 Location Information")

    col1, col2 = st.columns(2)

    with col1:

        postal_code = st.number_input(
            "Postal Code",
            value=560001
        )

        latitude = st.number_input(
            "Latitude",
            value=47.5112,
            format="%.6f"
        )

    with col2:

        longitude = st.number_input(
            "Longitude",
            value=-122.2570,
            format="%.6f"
        )

    st.divider()

    # =====================================================
    # Other Information
    # =====================================================

    st.subheader("ℹ Other Information")

    col1, col2 = st.columns(2)

    with col1:

        waterfront = st.selectbox(
            "Waterfront",
            [0, 1]
        )

        views = st.slider(
            "Views",
            0,
            4,
            0
        )

        built_year = st.number_input(
            "Built Year",
            1900,
            2026,
            2015
        )

    with col2:

        renovation_year = st.number_input(
            "Renovation Year",
            0,
            2026,
            0
        )

        schools_nearby = st.number_input(
            "Schools Nearby",
            min_value=0,
            value=3
        )

        airport_distance = st.number_input(
            "Distance From Airport (km)",
            min_value=0.0,
            value=15.0
        )

    st.divider()

    predict = st.button(
        "🔮 Predict House Price",
        use_container_width=True
    )