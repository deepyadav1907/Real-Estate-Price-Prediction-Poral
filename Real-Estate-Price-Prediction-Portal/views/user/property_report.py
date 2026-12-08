import hashlib

# Python 3.8 compatibility for newer ReportLab versions.
_original_md5 = hashlib.md5


def _md5_compatible(data=b"", *args, **kwargs):
    kwargs.pop("usedforsecurity", None)
    return _original_md5(data, *args, **kwargs)


hashlib.md5 = _md5_compatible

import streamlit as st
import pandas as pd
from pathlib import Path
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from database.prediction_db import get_user_predictions


BASE_DIR = Path(__file__).resolve().parents[2]
DATASET_PATH = BASE_DIR / "dataset" / "house_prices_india.csv"


def load_dataset():
    if not DATASET_PATH.exists():
        return None

    try:
        df = pd.read_csv(DATASET_PATH)
        df.columns = (
            df.columns
            .str.strip()
            .str.lower()
            .str.replace(" ", "_", regex=False)
        )
        return df
    except Exception:
        return None


def prepare_price(df):
    df = df.copy()
    price_column = find_column(
        df,
        ["price", "property_price", "selling_price", "amount"]
    )

    if price_column is None:
        return None

    df["report_price"] = (
        df[price_column]
        .astype(str)
        .str.replace("₹", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    df["report_price"] = pd.to_numeric(df["report_price"], errors="coerce")
    return df.dropna(subset=["report_price"])


def find_column(df, possible_names):
    for name in possible_names:
        if name in df.columns:
            return name
    return None


def format_price(value):
    try:
        value = float(value)
    except (ValueError, TypeError):
        return "₹ 0"

    if value >= 10000000:
        return f"₹ {value / 10000000:.2f} Cr"
    if value >= 100000:
        return f"₹ {value / 100000:.2f} Lakh"
    return f"₹ {value:,.0f}"


def get_location_analysis(df):
    location_column = find_column(df, ["city", "location"])
    if not location_column:
        return pd.DataFrame(), None

    data = (
        df.groupby(location_column)["report_price"]
        .agg(["count", "mean", "median", "min"])
        .reset_index()
        .rename(columns={
            location_column: "Location",
            "count": "Properties",
            "mean": "Average Price",
            "median": "Median Price",
            "min": "Lowest Price"
        })
        .sort_values("Average Price", ascending=True)
        .reset_index(drop=True)
    )
    data.insert(0, "Rank", range(1, len(data) + 1))
    return data, location_column


def get_locality_analysis(df):
    city_col = find_column(df, ["city"])
    locality_col = find_column(df, ["locality", "location", "area"])

    if not locality_col:
        return pd.DataFrame()

    group_cols = [locality_col]
    if city_col:
        group_cols = [city_col, locality_col]

    data = (
        df.groupby(group_cols)["report_price"]
        .agg(["count", "mean", "min"])
        .reset_index()
        .rename(columns={
            "count": "Properties",
            "mean": "Average Price",
            "min": "Lowest Price"
        })
        .sort_values("Average Price", ascending=True)
        .reset_index(drop=True)
    )

    if city_col:
        data = data.rename(columns={city_col: "City", locality_col: "Locality"})
    else:
        data = data.rename(columns={locality_col: "Locality"})

    data.insert(0, "Rank", range(1, len(data) + 1))
    return data


def get_price_trend(df):
    ranges = [
        ("Below ₹50 Lakh", df["report_price"] < 5000000),
        ("₹50 Lakh – ₹1 Crore", (df["report_price"] >= 5000000) & (df["report_price"] < 10000000)),
        ("₹1 Crore – ₹2 Crore", (df["report_price"] >= 10000000) & (df["report_price"] < 20000000)),
        ("Above ₹2 Crore", df["report_price"] >= 20000000),
    ]

    total = len(df)
    rows = []
    for label, condition in ranges:
        count = int(condition.sum())
        share = (count / total * 100) if total else 0
        rows.append({
            "Price Range": label,
            "Properties": count,
            "Share": f"{share:.1f}%"
        })
    return pd.DataFrame(rows)


def get_prediction_table(user_id):
    rows = get_user_predictions(user_id)
    if not rows:
        return pd.DataFrame()

    data = []
    for row in rows:
        data.append({
            "ID": row[0],
            "Area (SqFt)": row[2],
            "BHK": row[3],
            "Bathrooms": row[4],
            "Location": row[5],
            "Predicted Price": format_price(row[6]),
            "Date": row[7]
        })
    return pd.DataFrame(data)


def display_price_table(df):
    shown = df.copy()
    for column in ["Average Price", "Median Price", "Lowest Price"]:
        if column in shown.columns:
            shown[column] = shown[column].apply(format_price)
    return shown


def create_pdf(df, location_data, locality_data, trend_data, prediction_data):
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=28,
        leftMargin=28,
        topMargin=28,
        bottomMargin=28
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle", parent=styles["Title"], alignment=TA_CENTER,
        fontSize=20, spaceAfter=10
    )
    heading_style = ParagraphStyle(
        "Heading", parent=styles["Heading2"], fontSize=13,
        spaceBefore=12, spaceAfter=7
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["BodyText"], fontSize=9, leading=13,
        spaceAfter=7
    )

    story = [
        Paragraph("PROPERTY MARKET REPORT", title_style),
        Paragraph(
            "Location-wise property price comparison, market price ranges and personal prediction history.",
            body_style
        )
    ]

    summary = [
        ["Total Properties", f"{len(df):,}"],
        ["Average Price", format_price(df["report_price"].mean())],
        ["Median Price", format_price(df["report_price"].median())],
        ["Lowest Price", format_price(df["report_price"].min())],
        ["Highest Price", format_price(df["report_price"].max())],
    ]
    story.append(Paragraph("1. Market Overview", heading_style))
    story.append(make_table(summary, [220, 220], header=False))

    if not location_data.empty:
        story.append(Paragraph("2. Location-wise Property Comparison", heading_style))
        loc = display_price_table(location_data)
        story.append(make_dataframe_table(loc, [40, 120, 80, 115, 115, 115]))

        best = location_data.iloc[0]
        story.append(Paragraph("3. Recommendation", heading_style))
        story.append(Paragraph(
            f"<b>{best['Location']}</b> has the lowest average recorded property price "
            f"among the analyzed locations, at <b>{format_price(best['Average Price'])}</b>. "
            "This makes it a useful starting point for users looking for comparatively budget-friendly options. "
            "The recommendation is based on the project's dataset and is not a guarantee of current market prices.",
            body_style
        ))

    if not locality_data.empty:
        story.append(Paragraph("4. Budget-Friendly Localities", heading_style))
        loc_cols = ["Rank"] + (["City", "Locality"] if "City" in locality_data.columns else ["Locality"]) + ["Properties", "Average Price", "Lowest Price"]
        local = locality_data[loc_cols].head(15).copy()
        for col in ["Average Price", "Lowest Price"]:
            local[col] = local[col].apply(format_price)
        widths = [40, 110, 120, 75, 110, 110] if "City" in local.columns else [40, 160, 80, 120, 120]
        story.append(make_dataframe_table(local, widths))

    story.append(Paragraph("5. Property Price Range Trend", heading_style))
    story.append(make_dataframe_table(trend_data, [220, 150, 100]))

    story.append(Paragraph("6. My Prediction History", heading_style))
    if prediction_data.empty:
        story.append(Paragraph("No saved predictions are available for this user.", body_style))
    else:
        story.append(make_dataframe_table(prediction_data, [40, 90, 55, 65, 110, 120, 110]))

    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "Important: This report uses the project's available property dataset and the user's saved ML predictions. "
        "It is intended as a planning/reference tool. Actual property prices may vary.",
        body_style
    ))

    document.build(story)
    buffer.seek(0)
    return buffer


def make_table(data, widths, header=False):
    table = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#18375A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ]
    table.setStyle(TableStyle(commands))
    return table


def make_dataframe_table(dataframe, widths):
    data = [list(dataframe.columns)] + dataframe.fillna("-").astype(str).values.tolist()
    return make_table(data, widths, header=True)


def show_property_report():
    st.title("📊 Property Market Report")
    st.write(
        "Compare property locations, prices and trends. No input is required. "
        "The report is generated automatically from the project dataset."
    )

    df = load_dataset()
    if df is None:
        st.error("Property dataset could not be found.")
        return

    df = prepare_price(df)
    if df is None or df.empty:
        st.error("Valid property price data is not available.")
        return

    location_data, _ = get_location_analysis(df)
    locality_data = get_locality_analysis(df)
    trend_data = get_price_trend(df)
    user_id = st.session_state.user["id"]
    prediction_data = get_prediction_table(user_id)

    # ========================================================
    # RECOMMENDATION
    # ========================================================
    if not location_data.empty:
        best = location_data.iloc[0]
        st.success(
            f"🏆 Recommended Starting Location: {best['Location']} — "
            f"average recorded price {format_price(best['Average Price'])}"
        )

    # ========================================================
    # LOCATION TABLE
    # ========================================================
    st.subheader("📍 Location-wise Property Comparison")
    st.caption("Locations are ranked from lower to higher average recorded property price.")
    st.dataframe(
        display_price_table(location_data),
        use_container_width=True,
        hide_index=True
    )

    # ========================================================
    # LOCALITY TABLE
    # ========================================================
    st.subheader("🏘️ Budget-Friendly Localities")
    st.caption("These localities have comparatively lower recorded average prices in the dataset.")
    if locality_data.empty:
        st.info("Locality data is not available.")
    else:
        shown_locality = locality_data.head(15).copy()
        for column in ["Average Price", "Lowest Price"]:
            shown_locality[column] = shown_locality[column].apply(format_price)
        st.dataframe(
            shown_locality,
            use_container_width=True,
            hide_index=True
        )

    # ========================================================
    # PRICE TREND TABLE
    # ========================================================
    st.subheader("📈 Property Price Range Trend")
    st.dataframe(
        trend_data,
        use_container_width=True,
        hide_index=True
    )

    # ========================================================
    # USER PREDICTIONS
    # ========================================================
    st.subheader("📜 My Prediction History")
    if prediction_data.empty:
        st.info("No saved predictions are available yet.")
    else:
        st.dataframe(
            prediction_data,
            use_container_width=True,
            hide_index=True
        )

    # ========================================================
    # DOWNLOAD
    # ========================================================
    st.divider()
    st.subheader("📥 Download Report")
    st.write("The PDF contains the same tables shown above, including your saved predictions.")

    pdf_file = create_pdf(
        df,
        location_data,
        locality_data,
        trend_data,
        prediction_data
    )

    st.download_button(
        label="📥 Download Complete Property Market Report (PDF)",
        data=pdf_file,
        file_name="Property_Market_Report.pdf",
        mime="application/pdf",
        use_container_width=True,
        key="download_property_market_report"
    )
