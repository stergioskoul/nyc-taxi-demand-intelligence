
from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "Data" / "forecasting"
REPORTS_DIR = PROJECT_DIR / "Reports" / "forecasting"


# 1. Load final test predictions

df = pd.read_csv(
    DATA_DIR / "final_test_predictions.csv",
    parse_dates=["pickup_datetime"]
).set_index("pickup_datetime").sort_index()

df = df[["actual_trips", "XGBoost", "Naive"]].copy()

df = df.rename(columns={
    "XGBoost": "predicted_trips",
    "Naive": "naive_prediction"
})


# 2. Calculate residuals and errors

df["residual"] = (
    df["actual_trips"] - df["predicted_trips"]
)

df["absolute_error"] = df["residual"].abs()

df["squared_error"] = df["residual"] ** 2

df["absolute_percentage_error"] = (
    df["absolute_error"]
    / df["actual_trips"].replace(0, np.nan)
) * 100

df["naive_absolute_error"] = (
    df["actual_trips"] - df["naive_prediction"]
).abs()


# 3. Add calendar features

df["hour"] = df.index.hour

df["date"] = df.index.date

df["day_of_week"] = df.index.day_of_week

df["day_name"] = df.index.day_name()

df["day_type"] = np.where(
    df["day_of_week"] >= 5,
    "Weekend",
    "Weekday"
)


# 4. Overall residual statistics

print("\n=== OVERALL RESIDUAL STATISTICS ===")

print(
    df["residual"].describe().round(2).to_string()
)

mean_error = df["residual"].mean()

median_error = df["residual"].median()

underprediction_rate = (
    df["residual"] > 0
).mean() * 100

overprediction_rate = (
    df["residual"] < 0
).mean() * 100

print(f"\nMean Error: {mean_error:.2f}")
print(f"Median Error: {median_error:.2f}")

print(
    f"Underprediction rate: "
    f"{underprediction_rate:.2f}%"
)

print(
    f"Overprediction rate: "
    f"{overprediction_rate:.2f}%"
)

print(
    f"Total actual trips: "
    f"{df['actual_trips'].sum():,.0f}"
)

print(
    f"Total predicted trips: "
    f"{df['predicted_trips'].sum():,.0f}"
)


# 5. Reusable grouped error analysis

def grouped_error_analysis(data, group_column):

    summary = data.groupby(
        group_column,
        observed=True
    ).agg(
        observations=("actual_trips", "size"),
        average_actual_trips=("actual_trips", "mean"),
        total_actual_trips=("actual_trips", "sum"),
        mean_error=("residual", "mean"),
        MAE=("absolute_error", "mean"),
        MSE=("squared_error", "mean"),
        MAPE=("absolute_percentage_error", "mean"),
        total_absolute_error=("absolute_error", "sum"),
        naive_MAE=("naive_absolute_error", "mean")
    )

    summary["RMSE"] = np.sqrt(summary["MSE"])

    summary["WAPE"] = (
        summary["total_absolute_error"]
        / summary["total_actual_trips"]
    ) * 100

    summary["MAE_improvement_pct"] = (
        (summary["naive_MAE"] - summary["MAE"])
        / summary["naive_MAE"].replace(0, np.nan)
    ) * 100

    return summary.drop(
        columns=["MSE", "total_absolute_error"]
    ).reset_index()


# 6. Error analysis by hour

hourly_errors = grouped_error_analysis(
    df, "hour"
)

print("\n=== ERROR ANALYSIS BY HOUR ===")

print(
    hourly_errors.round(2).to_string(index=False)
)


# 7. Error analysis by day type

day_type_errors = grouped_error_analysis(
    df, "day_type"
)

print("\n=== ERROR ANALYSIS BY DAY TYPE ===")

print(
    day_type_errors.round(2).to_string(index=False)
)


# 8. Error analysis by demand level

df["demand_level"] = pd.qcut(
    df["actual_trips"],
    q=4,
    labels=[
        "Low",
        "Medium-Low",
        "Medium-High",
        "High"
    ]
)

demand_level_errors = grouped_error_analysis(
    df, "demand_level"
)

print("\n=== ERROR ANALYSIS BY DEMAND LEVEL ===")

print(
    demand_level_errors.round(2).to_string(index=False)
)


# 9. Daily error analysis

daily_errors = grouped_error_analysis(
    df, "date"
)

print("\n=== TOP 5 DAYS BY MAE ===")

print(
    daily_errors.nlargest(5, "MAE")
    .round(2)
    .to_string(index=False)
)


# 10. Worst individual forecasts

worst_predictions = df.nlargest(
    10, "absolute_error"
)[[
    "actual_trips",
    "predicted_trips",
    "residual",
    "absolute_error",
    "absolute_percentage_error"
]]

print("\n=== TOP 10 WORST FORECASTS ===")

print(
    worst_predictions.round(2).to_string()
)


# 11. January 25-26 anomaly analysis

anomaly_mask = (
    (df.index >= "2026-01-25")
    & (df.index < "2026-01-27")
)

df["evaluation_period"] = np.where(
    anomaly_mask,
    "January 25-26",
    "Rest of January"
)

anomaly_errors = grouped_error_analysis(
    df, "evaluation_period"
)

print("\n=== ANOMALY PERIOD ERROR ANALYSIS ===")

print(
    anomaly_errors.round(2).to_string(index=False)
)


# 12. Residual autocorrelation

print("\n=== RESIDUAL AUTOCORRELATION ===")

for lag in [1, 2, 3, 24, 48, 168]:

    correlation = df["residual"].autocorr(lag=lag)

    print(
        f"Lag {lag:>3} hours: "
        f"{correlation:.4f}"
    )


# 13. Export results

df.to_csv(
    DATA_DIR / "test_residuals.csv"
)

exports = {
    "hourly_errors.csv": hourly_errors,
    "day_type_errors.csv": day_type_errors,
    "demand_level_errors.csv": demand_level_errors,
    "daily_errors.csv": daily_errors,
    "anomaly_period_errors.csv": anomaly_errors
}

for filename, dataset in exports.items():

    dataset.to_csv(
        REPORTS_DIR / filename,
        index=False
    )

worst_predictions.to_csv(
    REPORTS_DIR / "worst_predictions.csv"
)

print("\nResidual analysis completed successfully!")
