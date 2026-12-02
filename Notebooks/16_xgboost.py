
from pathlib import Path
import pandas as pd
import numpy as np

from xgboost import XGBRegressor

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "data" / "forecasting"
REPORTS_DIR = PROJECT_DIR / "reports" / "forecasting"


# 1. Load datasets

train = pd.read_csv(
    DATA_DIR / "train.csv",
    parse_dates=["pickup_datetime"]
).set_index("pickup_datetime")

validation = pd.read_csv(
    DATA_DIR / "validation.csv",
    parse_dates=["pickup_datetime"]
).set_index("pickup_datetime")


# 2. Separate features and target

X_train = train.drop(columns=["total_trips"])
y_train = train["total_trips"]

X_validation = validation.drop(columns=["total_trips"])
y_validation = validation["total_trips"]


# 3. Initialize XGBoost

model = XGBRegressor(
    objective="reg:squarederror",
    n_estimators=300,
    learning_rate=0.05,
    max_depth=5,
    min_child_weight=5,
    subsample=0.8,
    colsample_bytree=0.8,
    reg_alpha=0.1,
    reg_lambda=1.0,
    importance_type="gain",
    random_state=42,
    n_jobs=-1
)


# 4. Train model

print("\nTraining XGBoost...")

model.fit(X_train, y_train)


# 5. Generate predictions

train_predictions = np.maximum(
    model.predict(X_train), 0
)

validation_predictions = np.maximum(
    model.predict(X_validation), 0
)


# 6. Evaluation function

def evaluate_forecast(actual, predicted):

    actual = np.asarray(actual)
    predicted = np.asarray(predicted)

    errors = actual - predicted

    mae = np.mean(np.abs(errors))

    rmse = np.sqrt(np.mean(errors ** 2))

    nonzero = actual != 0

    mape = np.mean(
        np.abs(errors[nonzero] / actual[nonzero])
    ) * 100

    wape = (
        np.sum(np.abs(errors)) /
        np.sum(np.abs(actual))
    ) * 100

    return {
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape,
        "WAPE": wape
    }


# 7. Evaluate model

train_metrics = evaluate_forecast(
    y_train,
    train_predictions
)

validation_metrics = evaluate_forecast(
    y_validation,
    validation_predictions
)

performance = pd.DataFrame([
    {"Dataset": "Training", **train_metrics},
    {"Dataset": "Validation", **validation_metrics}
])

print("\n=== XGBOOST PERFORMANCE ===")
print(performance.round(2).to_string(index=False))


# 8. Compare all models

comparison = pd.read_csv(
    REPORTS_DIR / "model_comparison_validation.csv"
)

comparison = comparison[
    comparison["Model"] != "XGBoost"
]

xgboost_results = pd.DataFrame([{
    "Model": "XGBoost",
    **validation_metrics
}])

comparison = pd.concat(
    [comparison, xgboost_results],
    ignore_index=True
).sort_values("MAE")

print("\n=== VALIDATION MODEL COMPARISON ===")
print(comparison.round(2).to_string(index=False))


# 9. Feature importance

importance = pd.DataFrame({
    "Feature": X_train.columns,
    "Importance": model.feature_importances_
}).sort_values("Importance", ascending=False)

importance["Importance (%)"] = (
    importance["Importance"] * 100
)

print("\n=== FEATURE IMPORTANCE ===")
print(importance.round(4).to_string(index=False))


# 10. Export results

predictions = pd.DataFrame({
    "actual_trips": y_validation,
    "predicted_trips": validation_predictions
})

predictions.to_csv(
    DATA_DIR / "xgboost_validation_predictions.csv"
)

performance.to_csv(
    REPORTS_DIR / "xgboost_metrics.csv",
    index=False
)

importance.to_csv(
    REPORTS_DIR / "xgboost_feature_importance.csv",
    index=False
)

comparison.to_csv(
    REPORTS_DIR / "model_comparison_validation.csv",
    index=False
)

print("\nXGBoost results exported successfully!")
