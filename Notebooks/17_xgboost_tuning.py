
from pathlib import Path
import pandas as pd
import numpy as np
import json

from xgboost import XGBRegressor
from sklearn.model_selection import TimeSeriesSplit
from sklearn.model_selection import RandomizedSearchCV

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "data" / "forecasting"
REPORTS_DIR = PROJECT_DIR / "reports" / "forecasting"


# 1. Load datasets

train = pd.read_csv(
    DATA_DIR / "train.csv",
    parse_dates=["pickup_datetime"]
).set_index("pickup_datetime").sort_index()

validation = pd.read_csv(
    DATA_DIR / "validation.csv",
    parse_dates=["pickup_datetime"]
).set_index("pickup_datetime").sort_index()


# 2. Separate features and target

X_train = train.drop(columns=["total_trips"])
y_train = train["total_trips"]

X_validation = validation.drop(columns=["total_trips"])
y_validation = validation["total_trips"]


# 3. Define time series cross-validation

tscv = TimeSeriesSplit(n_splits=5)

print("\n=== TIME SERIES CROSS-VALIDATION ===")

for fold, (train_idx, val_idx) in enumerate(
    tscv.split(X_train), start=1
):

    print(f"\nFold {fold}")

    print(f"Training rows: {len(train_idx):,}")
    print(f"Validation rows: {len(val_idx):,}")

    print(
        f"Training period: "
        f"{X_train.index[train_idx[0]]} to "
        f"{X_train.index[train_idx[-1]]}"
    )

    print(
        f"Validation period: "
        f"{X_train.index[val_idx[0]]} to "
        f"{X_train.index[val_idx[-1]]}"
    )


# 4. Define hyperparameter search space

param_distributions = {
    "n_estimators": [200, 300, 500, 700],
    "learning_rate": [0.01, 0.03, 0.05, 0.1],
    "max_depth": [3, 4, 5, 6, 7],
    "min_child_weight": [1, 3, 5, 10],
    "subsample": [0.7, 0.8, 0.9, 1.0],
    "colsample_bytree": [0.7, 0.8, 0.9, 1.0],
    "reg_alpha": [0, 0.1, 0.5, 1.0],
    "reg_lambda": [1, 2, 5, 10]
}


# 5. Initialize base model

model = XGBRegressor(
    objective="reg:squarederror",
    importance_type="gain",
    random_state=42,
    n_jobs=1
)


# 6. Define evaluation function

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


# 7. Define consistent cross-validation scoring

def negative_clipped_mae(estimator, X, y):

    predicted = np.maximum(
        estimator.predict(X), 0
    )

    return -np.mean(
        np.abs(np.asarray(y) - predicted)
    )


# 8. Configure randomized search

search = RandomizedSearchCV(
    estimator=model,
    param_distributions=param_distributions,
    n_iter=30,
    scoring=negative_clipped_mae,
    cv=tscv,
    random_state=42,
    n_jobs=-1,
    verbose=1,
    refit=True,
    error_score="raise"
)


# 9. Run hyperparameter optimization

print("\nStarting XGBoost hyperparameter optimization...")

search.fit(X_train, y_train)

best_model = search.best_estimator_

print("\n=== BEST HYPERPARAMETERS ===")

for parameter, value in search.best_params_.items():
    print(f"{parameter}: {value}")

print(f"\nBest Cross-Validation MAE: {-search.best_score_:.2f}")


# 10. Evaluate optimized model

train_predictions = np.maximum(
    best_model.predict(X_train), 0
)

validation_predictions = np.maximum(
    best_model.predict(X_validation), 0
)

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

print("\n=== TUNED XGBOOST PERFORMANCE ===")
print(performance.round(2).to_string(index=False))


# 11. Compare with previous models

comparison = pd.read_csv(
    REPORTS_DIR / "model_comparison_validation.csv"
)

comparison = comparison[
    comparison["Model"] != "Tuned XGBoost"
]

original_mae = comparison.loc[
    comparison["Model"] == "XGBoost", "MAE"
].iloc[0]

tuned_results = pd.DataFrame([{
    "Model": "Tuned XGBoost",
    **validation_metrics
}])

comparison = pd.concat(
    [comparison, tuned_results],
    ignore_index=True
).sort_values("MAE")

print("\n=== VALIDATION MODEL COMPARISON ===")
print(comparison.round(2).to_string(index=False))

improvement = (
    (original_mae - validation_metrics["MAE"])
    / original_mae
) * 100

print("\n=== TUNING IMPROVEMENT ===")
print(f"Original XGBoost MAE: {original_mae:.2f}")
print(f"Tuned XGBoost MAE: {validation_metrics['MAE']:.2f}")
print(f"MAE improvement: {improvement:.2f}%")


# 12. Export results

cv_results = pd.DataFrame(search.cv_results_)

cv_results["mean_cv_mae"] = (
    -cv_results["mean_test_score"]
)

cv_results = cv_results.sort_values(
    "rank_test_score"
)

cv_results.to_csv(
    REPORTS_DIR / "xgboost_tuning_cv_results.csv",
    index=False
)

performance.to_csv(
    REPORTS_DIR / "tuned_xgboost_metrics.csv",
    index=False
)

comparison.to_csv(
    REPORTS_DIR / "model_comparison_validation.csv",
    index=False
)

predictions = pd.DataFrame({
    "actual_trips": y_validation,
    "predicted_trips": validation_predictions
})

predictions.to_csv(
    DATA_DIR / "tuned_xgboost_validation_predictions.csv"
)

with open(
    REPORTS_DIR / "xgboost_best_params.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        search.best_params_,
        file,
        indent=4
    )

print("\nHyperparameter optimization completed successfully!")
