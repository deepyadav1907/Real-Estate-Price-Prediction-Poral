import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

from preprocessing import clean_dataset
from feature_engineering import create_features

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(BASE_DIR / "dataset" / "housing.csv")

df = clean_dataset(df)
df = create_features(df)

# Remove text columns
df = df.select_dtypes(include=["number"])

corr = df.corr()

print(corr)

plt.figure(figsize=(10,8))
plt.imshow(corr, cmap="coolwarm", interpolation="nearest")
plt.colorbar()
plt.xticks(range(len(corr.columns)), corr.columns, rotation=90)
plt.yticks(range(len(corr.columns)), corr.columns)
plt.title("Correlation Matrix")
plt.tight_layout()

plt.show()