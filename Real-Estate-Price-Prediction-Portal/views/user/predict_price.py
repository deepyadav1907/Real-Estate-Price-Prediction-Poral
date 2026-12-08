import streamlit as st
from model.predict import predict_house_price

st.set_page_config(page_title="House Price Prediction", layout="wide")

st.title("🏠 House Price Prediction")

st.markdown("### Enter House Details")

col1, col2 = st.columns(2)

with col1:

    bedrooms = st.number_input(
        "Number of Bedrooms",
        min_value=1,
        max_value=20,
        value=3
    )

    bathrooms = st.number_input(
        "Number of Bathrooms",
        min_value=1.0,
        max_value=20.0,
        value=2.0
    )

    living_area = st.number_input(
        "Living Area (sq ft)",
        min_value=100,
        value=2000
    )

    lot_area = st.number_input(
        "Lot Area",
        min_value=500,
        value=5000
    )

    floors = st.number_input(
        "Number of Floors",
        min_value=1.0,
        max_value=5.0,
        value=2.0
    )

    waterfront = st.selectbox(
        "Waterfront Present",
        [0,1]
    )

    views = st.slider(
        "Number of Views",
        0,
        4,
        1
    )

    condition = st.slider(
        "House Condition",
        1,
        5,
        3
    )

with col2:

    grade = st.slider(
        "House Grade",
        1,
        13,
        7
    )

    area_without_basement = st.number_input(
        "Area excluding Basement",
        min_value=100,
        value=1800
    )

    basement_area = st.number_input(
        "Basement Area",
        min_value=0,
        value=200
    )

    built_year = st.number_input(
        "Built Year",
        min_value=1900,
        max_value=2026,
        value=2010
    )

    renovation_year = st.number_input(
        "Renovation Year (0 if never)",
        min_value=0,
        max_value=2026,
        value=0
    )

    postal_code = st.number_input(
        "Postal Code",
        value=98001
    )

    latitude = st.number_input(
        "Latitude",
        value=47.5
    )

    longitude = st.number_input(
        "Longitude",
        value=-122.2
    )

living_area_renov = st.number_input(
    "Living Area after Renovation",
    min_value=100,
    value=2000
)

lot_area_renov = st.number_input(
    "Lot Area after Renovation",
    min_value=500,
    value=5000
)

schools_nearby = st.slider(
    "Number of Schools Nearby",
    1,
    3,
    2
)

airport_distance = st.slider(
    "Distance from Airport (km)",
    50,
    80,
    65
)

# ===============================
# Feature Engineering
# ===============================

house_age = 2026 - built_year

renovated = 1 if renovation_year > 0 else 0

total_house_area = (
    area_without_basement +
    basement_area
)

bathroom_bedroom_ratio = bathrooms / bedrooms

luxury_house = 1 if (
    grade >= 9 and
    living_area >= 3000
) else 0

# ===============================
# Prediction
# ===============================

if st.button("Predict Price"):

    price = predict_house_price(

        bedrooms,
        bathrooms,
        living_area,
        lot_area,
        floors,
        waterfront,
        views,
        condition,
        grade,
        area_without_basement,
        basement_area,
        built_year,
        renovation_year,
        postal_code,
        latitude,
        longitude,
        living_area_renov,
        lot_area_renov,
        schools_nearby,
        airport_distance,
        house_age,
        renovated,
        total_house_area,
        bathroom_bedroom_ratio,
        luxury_house
    )

    st.success(
        f"Predicted House Price: ${price:,.2f}"
    )