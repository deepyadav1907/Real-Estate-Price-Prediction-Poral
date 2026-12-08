import pandas as pd

# -----------------------------
# Load Dataset
# -----------------------------
DATASET_PATH = "dataset/house_prices.csv"

try:
    df = pd.read_csv(DATASET_PATH)
except FileNotFoundError:
    print("Dataset not found!")
    exit()

print("=" * 60)
print("HOUSE PRICE DATASET INFORMATION")
print("=" * 60)

# Shape
print(f"\nDataset Shape : {df.shape}")

# Column Names
print("\nColumns:")
for col in df.columns:
    print(f" - {col}")

# Data Types
print("\nData Types:")
print(df.dtypes)

# Missing Values
print("\nMissing Values:")
print(df.isnull().sum())

# Duplicate Rows
print(f"\nDuplicate Rows : {df.duplicated().sum()}")

# Basic Statistics
print("\nNumerical Summary:")
print(df.describe())

print("\nFirst 5 Rows:")
print(df.head())

print("=" * 60)
print("DATASET CHECK COMPLETED")
print("=" * 60)