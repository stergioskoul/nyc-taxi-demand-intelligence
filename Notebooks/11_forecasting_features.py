
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "Data" / "forecasting"

INPUT_PATH = DATA_DIR / "hourly_taxi_demand.csv"
OUTPUT_PATH = DATA_DIR / "forecasting_features.csv"

df = pd.read_csv(
    INPUT_PATH,
    parse_dates=["pickup_datetime"]
)

df = df.set_index("pickup_datetime").sort_index()

# Regular local-clock hourly index
df = df.asfreq("h")

# 1. Calendar features

df["hour"] = df.index.hour
df["day_of_week"] = df.index.day_of_week
df["month"] = df.index.month

df["is_weekend"] = (
    df["day_of_week"] >= 5
).astype(int)


# 2. Lag features

lags = [1, 2, 3, 24, 48, 168, 336]

for lag in lags:
    df[f"lag_{lag}"] = df["total_trips"].shift(lag)


# 3. Rolling features

windows = [3, 24, 168]

for window in windows:
    df[f"rolling_mean_{window}"] = (
        df["total_trips"]
        .shift(1)
        .rolling(window=window)
        .mean()
    )


# 4. Data quality checks

print("\n=== MISSING VALUES BEFORE CLEANING ===")
print(df.isna().sum())

rows_before = len(df)

df = df.dropna()

rows_after = len(df)


# 5. Dataset summary

print("\n=== FEATURE ENGINEERING SUMMARY ===")

print(f"Rows before cleaning: {rows_before:,}")
print(f"Rows after cleaning: {rows_after:,}")
print(f"Rows removed: {rows_before - rows_after:,}")
print(f"Number of features: {len(df.columns) - 1}")

print(f"Start date: {df.index.min()}")
print(f"End date: {df.index.max()}")

print("\n=== FEATURE DATASET SAMPLE ===")
print(df.head().to_string())

print("\n=== MISSING VALUES AFTER CLEANING ===")
print(df.isna().sum())


# 6. Export dataset

df.to_csv(OUTPUT_PATH)

print(f"\nDataset saved to: {OUTPUT_PATH}")
