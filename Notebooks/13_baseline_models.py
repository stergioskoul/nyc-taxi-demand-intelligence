
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "Data" / "forecasting"
REPORTS_DIR = PROJECT_DIR / "Reports" / "forecasting"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)


# 1. Load validation dataset

validation = pd.read_csv(
    DATA_DIR / "validation.csv",
    parse_dates=["pickup_datetime"]
)

validation = validation.set_index(
    "pickup_datetime"
).sort_index()


# 2. Evaluation function

def evaluate_forecast(actual, predicted):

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


# 3. Baseline models

models = {
    "Naive": "lag_1",
    "Daily Seasonal Naive": "lag_24",
    "Weekly Seasonal Naive": "lag_168"
}

actual = validation["total_trips"]

results = []

predictions = pd.DataFrame(
    {"actual_trips": actual}
)


# 4. Evaluate each model

for model_name, feature in models.items():

    predicted = validation[feature]

    metrics = evaluate_forecast(
        actual,
        predicted
    )

    results.append({
        "Model": model_name,
        **metrics
    })

    predictions[model_name] = predicted


# 5. Compare model performance

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    "MAE"
).reset_index(drop=True)

print("\n=== BASELINE MODEL PERFORMANCE ===")
print("Dataset: Validation")
print(f"Observations: {len(validation):,}")

print("\n" + results_df.round(2).to_string(index=False))


# 6. Identify best baseline

best_model = results_df.iloc[0]

print("\n=== BEST BASELINE MODEL ===")

print(f"Model: {best_model['Model']}")
print(f"MAE: {best_model['MAE']:.2f}")
print(f"RMSE: {best_model['RMSE']:.2f}")
print(f"MAPE: {best_model['MAPE']:.2f}%")
print(f"WAPE: {best_model['WAPE']:.2f}%")


# 7. Export results

results_df.to_csv(
    REPORTS_DIR / "baseline_validation_metrics.csv",
    index=False
)

predictions.to_csv(
    DATA_DIR / "baseline_validation_predictions.csv"
)

print("\nBaseline results exported successfully!")
