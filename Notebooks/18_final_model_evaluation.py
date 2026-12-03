
from pathlib import Path
import pandas as pd
import numpy as np
import json
import joblib

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor


PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "Data" / "forecasting"
REPORTS_DIR = PROJECT_DIR / "Reports" / "forecasting"
MODELS_DIR = PROJECT_DIR / "models"

MODELS_DIR.mkdir(parents=True, exist_ok=True)


# 1. Load datasets

def load_dataset(filename):

    return pd.read_csv(
        DATA_DIR / filename,
        parse_dates=["pickup_datetime"]
    ).set_index("pickup_datetime").sort_index()


train = load_dataset("train.csv")
validation = load_dataset("validation.csv")
test = load_dataset("test.csv")


# 2. Combine training and validation

final_train = pd.concat(
    [train, validation]
).sort_index()

assert final_train.index.is_unique
assert test.index.is_unique
assert final_train.index.max() < test.index.min()

print("\n=== FINAL DATA SPLIT ===")

print(f"Training observations: {len(final_train):,}")
print(f"Test observations: {len(test):,}")

print(f"Training start: {final_train.index.min()}")
print(f"Training end: {final_train.index.max()}")

print(f"Test start: {test.index.min()}")
print(f"Test end: {test.index.max()}")


# 3. Separate features and target

X_train = final_train.drop(columns=["total_trips"])
y_train = final_train["total_trips"]

X_test = test.drop(columns=["total_trips"])
y_test = test["total_trips"]

assert X_train.columns.equals(X_test.columns)


# 4. Evaluation function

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


# 5. Initialize baseline models

baseline_models = {
    "Naive": "lag_1",
    "Daily Seasonal Naive": "lag_24",
    "Weekly Seasonal Naive": "lag_168"
}


# 6. Load tuned hyperparameters

with open(
    REPORTS_DIR / "xgboost_best_params.json",
    "r",
    encoding="utf-8"
) as file:

    best_params = json.load(file)


# 7. Initialize machine learning models

ml_models = {

    "Linear Regression": LinearRegression(),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        max_depth=15,
        min_samples_leaf=5,
        max_features=0.8,
        random_state=42,
        n_jobs=-1
    ),

    "XGBoost": XGBRegressor(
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
    ),

    "Tuned XGBoost": XGBRegressor(
        objective="reg:squarederror",
        importance_type="gain",
        random_state=42,
        n_jobs=-1,
        **best_params
    )
}


# 8. Prepare results

results = []

predictions = pd.DataFrame({
    "actual_trips": y_test
})


# 9. Evaluate baseline models

for model_name, feature in baseline_models.items():

    predicted = test[feature]

    metrics = evaluate_forecast(
        y_test,
        predicted
    )

    results.append({
        "Model": model_name,
        **metrics
    })

    predictions[model_name] = predicted


# 10. Retrain and evaluate ML models

for model_name, model in ml_models.items():

    print(f"\nTraining {model_name}...")

    model.fit(X_train, y_train)

    predicted = np.maximum(
        model.predict(X_test), 0
    )

    metrics = evaluate_forecast(
        y_test,
        predicted
    )

    results.append({
        "Model": model_name,
        **metrics
    })

    predictions[model_name] = predicted


# 11. Compare final test performance

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    "MAE"
).reset_index(drop=True)

print("\n=== FINAL TEST MODEL COMPARISON ===")
print(results_df.round(2).to_string(index=False))


# 12. Evaluate the preselected final model

selected_model_name = "XGBoost"

selected_results = results_df.loc[
    results_df["Model"] == selected_model_name
].iloc[0]

naive_mae = results_df.loc[
    results_df["Model"] == "Naive",
    "MAE"
].iloc[0]

improvement = (
    (naive_mae - selected_results["MAE"])
    / naive_mae
) * 100

print("\n=== SELECTED FINAL MODEL ===")

print(f"Model: {selected_model_name}")
print(f"Test MAE: {selected_results['MAE']:.2f}")
print(f"Test RMSE: {selected_results['RMSE']:.2f}")
print(f"Test MAPE: {selected_results['MAPE']:.2f}%")
print(f"Test WAPE: {selected_results['WAPE']:.2f}%")

print(f"MAE improvement over Naive: {improvement:.2f}%")


# 13. Compare validation and test performance

validation_results = pd.read_csv(
    REPORTS_DIR / "model_comparison_validation.csv"
)

comparison = validation_results.merge(
    results_df,
    on="Model",
    suffixes=("_validation", "_test")
)

comparison = comparison.sort_values("MAE_test")

print("\n=== VALIDATION VS TEST MAE ===")

print(
    comparison[
        ["Model", "MAE_validation", "MAE_test"]
    ].round(2).to_string(index=False)
)


# 14. Export final evaluation results

results_df.to_csv(
    REPORTS_DIR / "model_comparison_test.csv",
    index=False
)

comparison.to_csv(
    REPORTS_DIR / "validation_vs_test_comparison.csv",
    index=False
)

predictions.to_csv(
    DATA_DIR / "final_test_predictions.csv"
)


# 15. Save selected trained model

final_model = ml_models[selected_model_name]

final_model.save_model(
    str(MODELS_DIR / "final_xgboost_model.json")
)

joblib.dump(
    final_model,
    MODELS_DIR / "final_xgboost_model.joblib"
)


# 16. Save model metadata

metadata = {
    "model": selected_model_name,
    "forecast_horizon": "1 hour ahead",
    "target": "total_trips",
    "features": X_train.columns.tolist(),
    "training_rows": len(final_train),
    "test_rows": len(test),
    "training_start": str(final_train.index.min()),
    "training_end": str(final_train.index.max()),
    "test_start": str(test.index.min()),
    "test_end": str(test.index.max()),
    "selection_metric": "Validation MAE",
    "prediction_postprocessing": "Clip at zero",
    "test_metrics": {
        metric: float(selected_results[metric])
        for metric in ["MAE", "RMSE", "MAPE", "WAPE"]
    }
}

with open(
    MODELS_DIR / "model_metadata.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(metadata, file, indent=4)


print("\nFinal model evaluation completed successfully!")
