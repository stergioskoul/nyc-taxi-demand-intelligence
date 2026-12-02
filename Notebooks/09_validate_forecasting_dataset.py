
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_DIR
    / "data"
    / "forecasting"
    / "hourly_taxi_demand.csv"
)

df = pd.read_csv(
    DATA_PATH,
    parse_dates=["pickup_datetime"]
)

print("\n=== BASIC DATA QUALITY ===")

print(f"Total rows: {len(df):,}")
print(f"Duplicate timestamps: {df['pickup_datetime'].duplicated().sum()}")
print(f"Missing timestamps: {df['pickup_datetime'].isna().sum()}")
print(f"Missing trip counts: {df['total_trips'].isna().sum()}")
print(f"Negative trip counts: {(df['total_trips'] < 0).sum()}")
print(f"Zero trip counts: {(df['total_trips'] == 0).sum()}")
print(f"Chronologically sorted: {df['pickup_datetime'].is_monotonic_increasing}")

# Generate expected hourly timestamps
expected_hours = pd.date_range(
    start="2025-01-01 00:00:00",
    end="2026-01-31 23:00:00",
    freq="h"
)

actual_hours = pd.DatetimeIndex(df["pickup_datetime"])

missing_hours = expected_hours.difference(actual_hours)

print("\n=== TIME SERIES COMPLETENESS ===")

print(f"Expected hourly slots: {len(expected_hours):,}")
print(f"Actual observations: {len(actual_hours):,}")
print(f"Missing hourly slots: {len(missing_hours)}")

print("\nMissing hours:")
print(missing_hours)

print("\n=== LOWEST HOURLY DEMAND ===")

print(
    df.nsmallest(10, "total_trips")
    .to_string(index=False)
)

print("\n=== HIGHEST HOURLY DEMAND ===")

print(
    df.nlargest(10, "total_trips")
    .to_string(index=False)
)

print("\n=== MONTHLY SUMMARY ===")

monthly_summary = (
    df.groupby(df["pickup_datetime"].dt.to_period("M"))
    ["total_trips"]
    .agg(["count", "sum", "mean", "min", "max"])
    .round(2)
)

print(monthly_summary)
