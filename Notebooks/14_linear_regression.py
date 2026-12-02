
from pathlib import Path
import pandas as pd
import numpy as np

from sklearn.linear_model import LinearRegression

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "data" / "forecasting"
REPORTS_DIR = PROJECT_DIR / "reports" / "forecasting"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)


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


# 3. Train Linear Regression model

model = LinearRegression()

model.fit(X_train, y_train)


# 4. Generate predictions

train_predictions = np.maximum(
    model.predict(X_train), 0
)

validation_predictions = np.maximum(
    model.predict(X_validation), 0
)


# 5. Evaluation function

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


# 6. Evaluate model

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

print("\n=== LINEAR REGRESSION PERFORMANCE ===")
print(performance.round(2).to_string(index=False))


# 7. Compare with baseline models

baseline_results = pd.read_csv(
    REPORTS_DIR / "baseline_validation_metrics.csv"
)

linear_results = pd.DataFrame([{
    "Model": "Linear Regression",
    **validation_metrics
}])

comparison = pd.concat(
    [baseline_results, linear_results],
    ignore_index=True
).sort_values("MAE")

print("\n=== VALIDATION MODEL COMPARISON ===")
print(comparison.round(2).to_string(index=False))


# 8. Improvement over best baseline

best_baseline_mae = baseline_results["MAE"].min()

improvement = (
    (best_baseline_mae - validation_metrics["MAE"])
    / best_baseline_mae
) * 100

print("\n=== IMPROVEMENT OVER BEST BASELINE ===")
print(f"MAE improvement: {improvement:.2f}%")


# 9. Model coefficients

coefficients = pd.DataFrame({
    "Feature": X_train.columns,
    "Coefficient": model.coef_
})

print("\n=== MODEL COEFFICIENTS ===")
print(coefficients.round(4).to_string(index=False))

print(f"\nIntercept: {model.intercept_:.4f}")


# 10. Export results

predictions = pd.DataFrame({
    "actual_trips": y_validation,
    "predicted_trips": validation_predictions
})

predictions.to_csv(
    DATA_DIR / "linear_regression_validation_predictions.csv"
)

performance.to_csv(
    REPORTS_DIR / "linear_regression_metrics.csv",
    index=False
)

comparison.to_csv(
    REPORTS_DIR / "model_comparison_validation.csv",
    index=False
)

coefficients.to_csv(
    REPORTS_DIR / "linear_regression_coefficients.csv",
    index=False
)

print("\nLinear Regression results exported successfully!")
