import joblib
import pandas as pd
from pathlib import Path

# ==========================================================
# Load Model
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

model = joblib.load(BASE_DIR / "model" / "housing_model.pkl")
preprocessor = joblib.load(BASE_DIR / "model" / "preprocessor.pkl")

# ==========================================================
# Prediction Function
# ==========================================================

def predict_house_price(
    area_sqft,
    bhk,
    bathrooms,
    locality,
    city,
    property_type,
    property_age,
    floor_no,
    furnishing_status,
    parking,
    facing,
    gated_community,
    lift,
    balcony
):

    input_data = pd.DataFrame([{
        "Area_SqFt": area_sqft,
        "BHK": bhk,
        "Bathrooms": bathrooms,
        "Locality": locality,
        "City": city,
        "Property_Type": property_type,
        "Property_Age": property_age,
        "Floor_No": floor_no,
        "Furnishing_Status": furnishing_status,
        "Parking": parking,
        "Facing": facing,
        "Gated_Community": gated_community,
        "Lift": lift,
        "Balcony": balcony
    }])

    input_data = preprocessor.transform(input_data)

    price = model.predict(input_data)

    return float(price[0])

# ==========================================================
# Test
# ==========================================================

if __name__ == "__main__":

    price = predict_house_price(
        area_sqft=1200,
        bhk=2,
        bathrooms=2,
        locality="Whitefield",
        city="Bengaluru",
        property_type="Apartment",
        property_age=5,
        floor_no=8,
        furnishing_status="Semi-Furnished",
        parking=1,
        facing="East",
        gated_community="Yes",
        lift="Yes",
        balcony=2
    )

    print(f"Predicted Price : ₹ {price:,.2f}")