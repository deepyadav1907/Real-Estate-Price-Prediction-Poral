import os
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================================
# Load Dataset
# ==========================================================

DATASET_PATH = "dataset/house_prices.csv"

df = pd.read_csv(DATASET_PATH)

# ==========================================================
# Create output folder
# ==========================================================

OUTPUT_FOLDER = "reports"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ==========================================================
# Dataset Information
# ==========================================================

print("=" * 70)
print("EXPLORATORY DATA ANALYSIS")
print("=" * 70)

print("\nDataset Shape")
print(df.shape)

print("\nColumn Names")
print(df.columns.tolist())

print("\nData Types")
print(df.dtypes)

print("\nMissing Values")
print(df.isnull().sum())

print("\nDuplicate Rows :", df.duplicated().sum())

print("\nStatistical Summary")
print(df.describe())

# ==========================================================
# Correlation with Price
# ==========================================================

print("\nCorrelation with Price")

correlation = df.corr(numeric_only=True)["Price"].sort_values(ascending=False)

print(correlation)

correlation.to_csv(
    os.path.join(OUTPUT_FOLDER, "price_correlation.csv")
)

# ==========================================================
# Price Distribution
# ==========================================================

plt.figure(figsize=(8,5))
plt.hist(df["Price"], bins=40)

plt.title("House Price Distribution")
plt.xlabel("Price")
plt.ylabel("Number of Houses")

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_FOLDER, "price_distribution.png")
)

plt.close()

# ==========================================================
# Correlation Heatmap
# ==========================================================

corr = df.corr(numeric_only=True)

plt.figure(figsize=(14,10))

plt.imshow(corr)

plt.colorbar()

plt.xticks(
    range(len(corr.columns)),
    corr.columns,
    rotation=90
)

plt.yticks(
    range(len(corr.columns)),
    corr.columns
)

plt.title("Correlation Heatmap")

plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_FOLDER, "correlation_heatmap.png")
)

plt.close()

# ==========================================================
# Top Correlated Features
# ==========================================================

print("\nTop 10 Features Related to Price")

print(correlation.head(10))

print("\nEDA Completed Successfully")

print("\nReports Saved In : reports/")