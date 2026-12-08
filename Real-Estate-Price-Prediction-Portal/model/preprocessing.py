import joblib
import pandas as pd
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

# ==========================================================
# Paths
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "dataset" / "house_prices_india.csv"
MODEL_DIR = BASE_DIR / "model"

# ==========================================================
# Load Dataset
# ==========================================================

df = pd.read_csv(DATASET_PATH)

print("=" * 60)
print("PREPROCESSING")
print("=" * 60)
print("Dataset Shape :", df.shape)

# ==========================================================
# Features
# ==========================================================

FEATURES = [
    "Area_SqFt",
    "BHK",
    "Bathrooms",
    "Locality",
    "City",
    "Property_Type",
    "Property_Age",
    "Floor_No",
    "Furnishing_Status",
    "Parking",
    "Facing",
    "Gated_Community",
    "Lift",
    "Balcony"
]

TARGET = "Price"

X = df[FEATURES]
y = df[TARGET]

# ==========================================================
# Column Types
# ==========================================================

numeric_features = [
    "Area_SqFt",
    "BHK",
    "Bathrooms",
    "Property_Age",
    "Floor_No",
    "Parking",
    "Balcony"
]

categorical_features = [
    "Locality",
    "City",
    "Property_Type",
    "Furnishing_Status",
    "Facing",
    "Gated_Community",
    "Lift"
]

# ==========================================================
# Preprocessor
# ==========================================================

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features)
    ]
)

# ==========================================================
# Train Test Split
# ==========================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

# ==========================================================
# Transform
# ==========================================================

X_train = preprocessor.fit_transform(X_train)
X_test = preprocessor.transform(X_test)

# ==========================================================
# Save Preprocessor
# ==========================================================

MODEL_DIR.mkdir(exist_ok=True)

joblib.dump(preprocessor, MODEL_DIR / "preprocessor.pkl")

print("Training Samples :", X_train.shape[0])
print("Testing Samples  :", X_test.shape[0])
print("Preprocessor Saved Successfully")
print("=" * 60)

# ==========================================================
# Export
# ==========================================================

__all__ = [
    "X",
    "y",
    "X_train",
    "X_test",
    "y_train",
    "y_test",
    "preprocessor"
]