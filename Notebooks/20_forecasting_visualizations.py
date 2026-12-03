
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "Data" / "forecasting"
REPORTS_DIR = PROJECT_DIR / "Reports" / "forecasting"

OUTPUT_DIR = REPORTS_DIR / "visualizations"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# 1. Load datasets

df = pd.read_csv(
    DATA_DIR / "test_residuals.csv",
    parse_dates=["pickup_datetime"]
).set_index("pickup_datetime").sort_index()

comparison = pd.read_csv(
    REPORTS_DIR / "model_comparison_test.csv"
)

hourly_errors = pd.read_csv(
    REPORTS_DIR / "hourly_errors.csv"
)


# 2. Visualization settings

plt.style.use("dark_background")

BACKGROUND = "#111827"
ACTUAL = "#F5C542"
PREDICTED = "#60A5FA"
NEUTRAL = "#9CA3AF"

plt.rcParams.update({
    "figure.facecolor": BACKGROUND,
    "axes.facecolor": BACKGROUND,
    "axes.edgecolor": NEUTRAL,
    "axes.labelcolor": "white",
    "grid.alpha": 0.15,
    "font.size": 11,
    "axes.titlesize": 15,
    "axes.titleweight": "bold",
    "savefig.dpi": 180
})


def save_figure(fig, filename):

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / filename,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Saved: {filename}")


# 3. Daily actual vs predicted demand

daily = df[
    ["actual_trips", "predicted_trips"]
].resample("D").sum()

fig, ax = plt.subplots(figsize=(14, 5))

ax.plot(
    daily.index,
    daily["actual_trips"],
    color=ACTUAL,
    linewidth=2.2,
    label="Actual"
)

ax.plot(
    daily.index,
    daily["predicted_trips"],
    color=PREDICTED,
    linewidth=2,
    linestyle="--",
    label="Predicted"
)

ax.axvspan(
    pd.Timestamp("2026-01-25"),
    pd.Timestamp("2026-01-27"),
    color="white",
    alpha=0.08,
    label="Anomalous demand period"
)

ax.set_title("Daily Taxi Demand — Actual vs Predicted")
ax.set_ylabel("Daily trips")
ax.set_xlabel("January 2026")

ax.legend()
ax.grid(True)

save_figure(fig, "01_daily_actual_vs_predicted.png")


# 4. Hourly forecasting example

week = df.loc[
    (df.index >= "2026-01-12")
    & (df.index < "2026-01-19")
]

fig, ax = plt.subplots(figsize=(15, 5))

ax.plot(
    week.index,
    week["actual_trips"],
    color=ACTUAL,
    linewidth=1.8,
    label="Actual"
)

ax.plot(
    week.index,
    week["predicted_trips"],
    color=PREDICTED,
    linewidth=1.5,
    linestyle="--",
    label="Predicted"
)

ax.set_title(
    "Hourly Taxi Demand — January 12–18, 2026"
)

ax.set_ylabel("Hourly trips")
ax.set_xlabel("Date")

ax.legend()
ax.grid(True)

save_figure(fig, "02_hourly_actual_vs_predicted.png")


# 5. Model comparison

comparison = comparison.sort_values(
    "MAE",
    ascending=False
)

colors = [
    ACTUAL if model == "XGBoost"
    else PREDICTED if model == "Tuned XGBoost"
    else NEUTRAL
    for model in comparison["Model"]
]

fig, ax = plt.subplots(figsize=(11, 6))

bars = ax.barh(
    comparison["Model"],
    comparison["MAE"],
    color=colors
)

ax.bar_label(
    bars,
    fmt="%.2f",
    padding=6
)

ax.set_yticks(
    range(len(comparison)),
    labels=[
        "XGBoost (Selected)"
        if model == "XGBoost"
        else model
        for model in comparison["Model"]
    ]
)

ax.set_xlim(
    0,
    comparison["MAE"].max() * 1.15
)

ax.set_title("Forecasting Model Comparison — Test MAE")
ax.set_xlabel("Mean absolute error (trips/hour)")
ax.grid(axis="x")

save_figure(fig, "03_model_comparison.png")


# 6. Residual distribution

fig, ax = plt.subplots(figsize=(10, 5))

ax.hist(
    df["residual"],
    bins=50,
    color=PREDICTED,
    edgecolor=BACKGROUND,
    alpha=0.85
)

ax.axvline(
    0,
    color="white",
    linestyle="--",
    label="Zero error"
)

ax.axvline(
    df["residual"].mean(),
    color=ACTUAL,
    linewidth=2,
    label=f"Mean error: {df['residual'].mean():.2f}"
)

ax.set_title("Forecast Residual Distribution")
ax.set_xlabel("Residual (actual - predicted)")
ax.set_ylabel("Frequency")

ax.legend()
ax.grid(axis="y")

save_figure(fig, "04_residual_distribution.png")


# 7. Hourly error comparison

fig, ax = plt.subplots(figsize=(13, 5))

ax.plot(
    hourly_errors["hour"],
    hourly_errors["MAE"],
    color=ACTUAL,
    marker="o",
    label="XGBoost"
)

ax.plot(
    hourly_errors["hour"],
    hourly_errors["naive_MAE"],
    color=PREDICTED,
    marker="o",
    label="Naive"
)

ax.set_xticks(range(24))

ax.set_title("Forecasting Error by Hour of Day")
ax.set_xlabel("Hour of day")
ax.set_ylabel("MAE (trips/hour)")

ax.legend()
ax.grid(True)

save_figure(fig, "05_hourly_error_comparison.png")


# 8. Residuals over time

fig, ax = plt.subplots(figsize=(15, 5))

ax.plot(
    df.index,
    df["residual"],
    color=PREDICTED,
    linewidth=0.9
)

ax.axhline(
    0,
    color="white",
    linestyle="--",
    linewidth=1
)

ax.axvspan(
    pd.Timestamp("2026-01-25"),
    pd.Timestamp("2026-01-27"),
    color=ACTUAL,
    alpha=0.12,
    label="January 25–26"
)

ax.set_title("Forecast Residuals Over Time")
ax.set_ylabel("Actual - predicted trips")
ax.set_xlabel("January 2026")

ax.legend()
ax.grid(True)

save_figure(fig, "06_residuals_over_time.png")


print("\nAll forecasting visualizations saved successfully!")
