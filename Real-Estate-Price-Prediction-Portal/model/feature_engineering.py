import os
import pandas as pd

# =====================================================
# Load Clean Dataset
# =====================================================

DATASET_PATH = "dataset/house_prices_clean.csv"

df = pd.read_csv(DATASET_PATH)

print("=" * 60)
print("FEATURE ENGINEERING")
print("=" * 60)

print(f"\nDataset Shape : {df.shape}")

# =====================================================
# Age of House
# =====================================================

CURRENT_YEAR = 2026

df["House_Age"] = CURRENT_YEAR - df["Built Year"]

# =====================================================
# Renovated Property
# =====================================================

df["Renovated"] = (df["Renovation Year"] > 0).astype(int)

# =====================================================
# Total House Area
# =====================================================

df["Total_House_Area"] = (
    df["Area of the house(excluding basement)"]
    + df["Area of the basement"]
)

# =====================================================
# Bathroom Per Bedroom
# =====================================================

df["Bathroom_Bedroom_Ratio"] = (
    df["number of bathrooms"]
    / df["number of bedrooms"]
)

# Avoid division by zero
df["Bathroom_Bedroom_Ratio"] = (
    df["Bathroom_Bedroom_Ratio"]
    .replace([float("inf"), -float("inf")], 0)
    .fillna(0)
)

# =====================================================
# Luxury House
# =====================================================

df["Luxury_House"] = (
    (df["grade of the house"] >= 9)
    &
    (df["living area"] >= 3000)
).astype(int)

# =====================================================
# Save Feature Engineered Dataset
# =====================================================

OUTPUT_PATH = "dataset/house_prices_featured.csv"

df.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\nNew Features Added:")

print("- House_Age")
print("- Renovated")
print("- Total_House_Area")
print("- Bathroom_Bedroom_Ratio")
print("- Luxury_House")

print(f"\nFinal Shape : {df.shape}")

print("\nDataset Saved:")
print(OUTPUT_PATH)

print("=" * 60)