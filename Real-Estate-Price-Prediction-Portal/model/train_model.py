import joblib
import pandas as pd
from pathlib import Path

from model.preprocessing import (
    X_train,
    X_test,
    y_train,
    y_test,
    preprocessor
)

from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    GradientBoostingRegressor
)

from sklearn.model_selection import cross_val_score
from sklearn.metrics import (
    r2_score,
    mean_absolute_error,
    mean_squared_error
)

# ==========================================================
# Paths
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "model"
MODEL_DIR.mkdir(exist_ok=True)

# ==========================================================
# Models
# ==========================================================

models = {

    "Random Forest": RandomForestRegressor(
        n_estimators=500,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ),

    "Extra Trees": ExtraTreesRegressor(
        n_estimators=500,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingRegressor(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=5,
        random_state=42
    )

}

# ==========================================================
# Training
# ==========================================================

results = []
best_model = None
best_score = -1

print("=" * 70)
print("HOUSE PRICE MODEL TRAINING")
print("=" * 70)

for name, model in models.items():

    print(f"\nTraining {name}...")

    model.fit(X_train, y_train)

    prediction = model.predict(X_test)

    r2 = r2_score(y_test, prediction)
    mae = mean_absolute_error(y_test, prediction)
    rmse = mean_squared_error(y_test, prediction, squared=False)

    cv = cross_val_score(
        model,
        X_train,
        y_train,
        cv=5,
        scoring="r2",
        n_jobs=-1
    ).mean()

    print(f"R² Score : {r2:.4f}")
    print(f"CV Score : {cv:.4f}")
    print(f"MAE      : {mae:,.2f}")
    print(f"RMSE     : {rmse:,.2f}")

    results.append([
        name,
        r2,
        cv,
        mae,
        rmse
    ])

    if r2 > best_score:
        best_score = r2
        best_model = model

# ==========================================================
# Results
# ==========================================================

results = pd.DataFrame(
    results,
    columns=[
        "Model",
        "R2",
        "Cross Validation",
        "MAE",
        "RMSE"
    ]
)

print("\n")
print("=" * 70)
print(results.sort_values("R2", ascending=False))
print("=" * 70)

# ==========================================================
# Save Best Model
# ==========================================================

joblib.dump(best_model, MODEL_DIR / "housing_model.pkl")
joblib.dump(preprocessor, MODEL_DIR / "preprocessor.pkl")

print("\n✅ Best Model Saved Successfully")
print("Best R² :", round(best_score, 4))
print("=" * 70)