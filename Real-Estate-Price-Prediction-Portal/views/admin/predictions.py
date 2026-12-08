import streamlit as st
import pandas as pd
import plotly.express as px

from database.prediction_db import get_latest_predictions


# ============================================================
# PRICE FORMATTER
# ============================================================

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


# ============================================================
# PRICE VALUE FOR CHART
# ============================================================

def format_chart_price(value):
    try:
        value = float(value)

        if value >= 10000000:
            return f"₹ {value / 10000000:.2f} Cr"

        elif value >= 100000:
            return f"₹ {value / 100000:.2f} Lakh"

        else:
            return f"₹ {value:,.0f}"

    except (ValueError, TypeError):
        return "₹ 0"


# ============================================================
# ADMIN PREDICTION ANALYTICS
# ============================================================

def show_predictions_page():

    st.title("📈 Prediction Analytics")

    st.write(
        "Analyze property prediction trends, locations and price distribution"
    )

    # ========================================================
    # LOAD PREDICTION DATA
    # ========================================================

    data = get_latest_predictions()

    if not data:
        st.warning("No prediction data available")
        return

    # ========================================================
    # CREATE DATAFRAME
    # ========================================================

    try:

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

    except Exception as e:

        st.error(f"Prediction data error: {e}")
        return

    # ========================================================
    # DATA CLEANING
    # ========================================================

    df["predicted_price"] = pd.to_numeric(
        df["predicted_price"],
        errors="coerce"
    )

    df["bedrooms"] = pd.to_numeric(
        df["bedrooms"],
        errors="coerce"
    )

    df["bathrooms"] = pd.to_numeric(
        df["bathrooms"],
        errors="coerce"
    )

    df["location"] = (
        df["location"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

    df = df.dropna(
        subset=["predicted_price"]
    )

    if df.empty:
        st.warning("No valid prediction data available")
        return

    # ========================================================
    # SUMMARY VALUES
    # ========================================================

    highest_price = df["predicted_price"].max()

    average_price = df["predicted_price"].mean()

    lowest_price = df["predicted_price"].min()

    # ========================================================
    # SUMMARY CARDS
    # ========================================================

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "🔝 Highest Predicted Price",
            format_price(highest_price)
        )

    with col2:

        st.metric(
            "💰 Average Property Price",
            format_price(average_price)
        )

    with col3:

        st.metric(
            "🔻 Lowest Predicted Price",
            format_price(lowest_price)
        )

    st.divider()

    # ========================================================
    # PRICE DISTRIBUTION
    # ========================================================

    st.subheader("💰 Price Distribution")

    # --------------------------------------------------------
    # Create readable price ranges
    # --------------------------------------------------------

    min_price = df["predicted_price"].min()
    max_price = df["predicted_price"].max()

    if max_price <= 10000000:

        # Prices below ₹1 Cr
        bin_size = 100000

        start_price = (
            int(min_price // bin_size) * bin_size
        )

        end_price = (
            int(max_price // bin_size + 1) * bin_size
        )

    else:

        # Prices above ₹1 Cr
        bin_size = 10000000

        start_price = (
            int(min_price // bin_size) * bin_size
        )

        end_price = (
            int(max_price // bin_size + 1) * bin_size
        )

    # Make sure there is more than one range
    if start_price == end_price:
        end_price = start_price + bin_size

    bins = list(
        range(
            int(start_price),
            int(end_price + bin_size),
            int(bin_size)
        )
    )

    # --------------------------------------------------------
    # If there are too many bins, use 6 equal ranges
    # --------------------------------------------------------

    if len(bins) > 8:

        bins = list(
            pd.interval_range(
                start=start_price,
                end=end_price,
                periods=6
            )
        )

        price_ranges = []

        for interval in bins:

            price_ranges.append(
                {
                    "lower": interval.left,
                    "upper": interval.right
                }
            )

        price_chart_data = []

        for item in price_ranges:

            count = (
                (
                    (df["predicted_price"] >= item["lower"])
                    &
                    (df["predicted_price"] < item["upper"])
                )
                .sum()
            )

            price_chart_data.append(
                {
                    "lower": item["lower"],
                    "upper": item["upper"],
                    "Prediction Count": int(count)
                }
            )

        price_chart_data = pd.DataFrame(
            price_chart_data
        )

    else:

        price_chart_data = pd.DataFrame(
            {
                "lower": bins[:-1],
                "upper": bins[1:]
            }
        )

        counts = []

        for index, row in price_chart_data.iterrows():

            if index == len(price_chart_data) - 1:

                count = (
                    (
                        (df["predicted_price"] >= row["lower"])
                        &
                        (df["predicted_price"] <= row["upper"])
                    )
                    .sum()
                )

            else:

                count = (
                    (
                        (df["predicted_price"] >= row["lower"])
                        &
                        (df["predicted_price"] < row["upper"])
                    )
                    .sum()
                )

            counts.append(int(count))

        price_chart_data["Prediction Count"] = counts

    # --------------------------------------------------------
    # Create readable labels
    # --------------------------------------------------------

    price_chart_data["Price Range"] = (
        price_chart_data.apply(
            lambda row:
            f"{format_chart_price(row['lower'])} - "
            f"{format_chart_price(row['upper'])}",
            axis=1
        )
    )

    # Remove empty ranges
    price_chart_data = price_chart_data[
        price_chart_data["Prediction Count"] > 0
    ].copy()

    # --------------------------------------------------------
    # Display Price Chart
    # --------------------------------------------------------

    if not price_chart_data.empty:

        price_chart = px.bar(
            price_chart_data,
            x="Price Range",
            y="Prediction Count",
            text="Prediction Count",
            title="Property Price Distribution",
            labels={
                "Price Range": "Predicted Price Range",
                "Prediction Count": "Number of Predictions"
            }
        )

        price_chart.update_traces(
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Predictions: %{y}"
                "<extra></extra>"
            )
        )

        price_chart.update_layout(
            height=450,
            showlegend=False,
            xaxis=dict(
                title="Predicted Price Range",
                tickangle=-30
            ),
            yaxis=dict(
                title="Number of Predictions",
                rangemode="tozero"
            ),
            margin=dict(
                l=60,
                r=30,
                t=70,
                b=100
            )
        )

        st.plotly_chart(
            price_chart,
            use_container_width=True
        )

    else:

        st.info(
            "No price distribution data available"
        )

    # ========================================================
    # LOCATION ANALYTICS
    # ========================================================

    st.subheader("🏙 Location Analytics")

    # --------------------------------------------------------
    # Calculate average predicted price by location
    # --------------------------------------------------------

    location_data = (
        df.groupby("location", dropna=False)
        .agg(
            Average_Price=("predicted_price", "mean"),
            Prediction_Count=("predicted_price", "count")
        )
        .reset_index()
    )

    location_data = location_data[
        location_data["location"].astype(str).str.strip() != ""
    ].copy()

    # --------------------------------------------------------
    # Keep Top 10 locations by prediction count
    # --------------------------------------------------------

    if len(location_data) > 10:

        top_locations = (
            location_data
            .sort_values(
                by="Prediction_Count",
                ascending=False
            )
            .head(10)
            .copy()
        )

    else:

        top_locations = (
            location_data
            .sort_values(
                by="Prediction_Count",
                ascending=False
            )
            .copy()
        )

    # --------------------------------------------------------
    # Location Average Price Bar Chart
    # --------------------------------------------------------

    if not top_locations.empty:

        # Sort ascending so the largest value appears at top
        top_locations = top_locations.sort_values(
            by="Average_Price",
            ascending=True
        )

        top_locations["Average Price Label"] = (
            top_locations["Average_Price"]
            .apply(format_price)
        )

        location_chart = px.bar(
            top_locations,
            x="Average_Price",
            y="location",
            orientation="h",
            text="Average Price Label",
            title="Average Predicted Price by Location",
            labels={
                "location": "Location",
                "Average_Price": "Average Predicted Price"
            },
            custom_data=[
                "Prediction_Count"
            ]
        )

        location_chart.update_traces(
            textposition="outside",
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Average Price: %{text}<br>"
                "Predictions: %{customdata[0]}"
                "<extra></extra>"
            )
        )

        location_chart.update_layout(
            height=500,
            showlegend=False,
            xaxis=dict(
                title="Average Predicted Price",
                tickprefix="₹ ",
                rangemode="tozero"
            ),
            yaxis=dict(
                title="Location"
            ),
            margin=dict(
                l=120,
                r=100,
                t=70,
                b=60
            )
        )

        st.plotly_chart(
            location_chart,
            use_container_width=True
        )

        st.caption(
            "Showing the top 10 locations based on prediction count."
        )

    else:

        st.info(
            "No location data available"
        )

    st.divider()

    # ========================================================
    # BHK ANALYSIS
    # ========================================================

    st.subheader("🏠 BHK Analysis")

    # Remove invalid BHK values
    bhk_df = df.dropna(
        subset=["bedrooms"]
    ).copy()

    if not bhk_df.empty:

        # Convert BHK to integer
        bhk_df["bedrooms"] = (
            bhk_df["bedrooms"]
            .astype(int)
        )

        bhk_data = (
            bhk_df["bedrooms"]
            .value_counts()
            .sort_index()
            .reset_index()
        )

        bhk_data.columns = [
            "BHK",
            "Prediction Count"
        ]

        # Readable BHK labels
        bhk_data["BHK Label"] = (
            bhk_data["BHK"]
            .apply(
                lambda value: f"{value} BHK"
            )
        )

        # ----------------------------------------------------
        # BHK Donut Chart
        # ----------------------------------------------------

        bhk_chart = px.pie(
            bhk_data,
            names="BHK Label",
            values="Prediction Count",
            hole=0.58,
            title="Property Predictions by BHK"
        )

        bhk_chart.update_traces(
            textposition="inside",
            textinfo="label+percent",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Predictions: %{value}<br>"
                "Share: %{percent}"
                "<extra></extra>"
            )
        )

        bhk_chart.update_layout(
            height=500,
            showlegend=True,
            legend=dict(
                title="BHK",
                orientation="v"
            ),
            margin=dict(
                l=20,
                r=20,
                t=70,
                b=20
            )
        )

        st.plotly_chart(
            bhk_chart,
            use_container_width=True
        )

    else:

        st.info(
            "No BHK data available"
        )

    st.divider()

    # ========================================================
    # LATEST PREDICTIONS TABLE
    # ========================================================

    st.subheader("📋 Latest Predictions")

    display_df = df.copy()

    # Format predicted price
    display_df["predicted_price"] = (
        display_df["predicted_price"]
        .apply(format_price)
    )

    # Format area
    display_df["area"] = (
        display_df["area"]
        .apply(
            lambda value:
            f"{float(value):,.0f}"
            if pd.notna(value)
            and str(value).replace(".", "", 1).isdigit()
            else value
        )
    )

    # Rename columns
    display_df.columns = [
        "ID",
        "Username",
        "Area",
        "Location",
        "Predicted Price",
        "Bedrooms",
        "Bathrooms"
    ]

    # Display table
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

