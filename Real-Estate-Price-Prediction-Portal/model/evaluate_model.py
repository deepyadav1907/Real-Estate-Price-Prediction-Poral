import joblib
import pandas as pd
from pathlib import Path

from sklearn.metrics import (
    r2_score,
    mean_absolute_error,
    mean_squared_error
)

from preprocessing import clean_dataset
from feature_engineering import create_features

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "model" / "housing_model.pkl"
DATASET_PATH = BASE_DIR / "dataset" / "housing.csv"

# Load model
model = joblib.load(MODEL_PATH)

# Load dataset
df = pd.read_csv(DATASET_PATH)

# Clean dataset
df = clean_dataset(df)

# Feature engineering
df = create_features(df)

# Remove unnecessary columns
df.drop(
    columns=[
        "Name",
        "Property Title",
        "Description"
    ],
    inplace=True
)

X = df.drop(columns=["Price"])
y = df["Price"]

prediction = model.predict(X)

print("=" * 60)
print("MODEL EVALUATION")
print("=" * 60)

print("R² Score :", round(r2_score(y, prediction), 4))
print("MAE      :", round(mean_absolute_error(y, prediction), 2))
print("RMSE     :", round(mean_squared_error(y, prediction) ** 0.5, 2))