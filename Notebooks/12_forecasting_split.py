
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "forecasting"

INPUT_PATH = DATA_DIR / "forecasting_features.csv"

df = pd.read_csv(
    INPUT_PATH,
    parse_dates=["pickup_datetime"]
)

df = df.set_index("pickup_datetime").sort_index()


# 1. Chronological split

train = df.loc[
    df.index < "2025-12-01"
].copy()

validation = df.loc[
    (df.index >= "2025-12-01") &
    (df.index < "2026-01-01")
].copy()

test = df.loc[
    df.index >= "2026-01-01"
].copy()


# 2. Split validation

assert len(train) + len(validation) + len(test) == len(df)

assert train.index.max() < validation.index.min()

assert validation.index.max() < test.index.min()

assert df.index.is_unique

assert df.index.is_monotonic_increasing


# 3. Dataset summary

datasets = {
    "Training": train,
    "Validation": validation,
    "Test": test
}

print("\n=== CHRONOLOGICAL DATA SPLIT ===")

for name, dataset in datasets.items():

    percentage = len(dataset) / len(df) * 100

    print(f"\n{name.upper()} SET")
    print(f"Rows: {len(dataset):,}")
    print(f"Percentage: {percentage:.2f}%")
    print(f"Start date: {dataset.index.min()}")
    print(f"End date: {dataset.index.max()}")
    print(f"Average hourly trips: {dataset['total_trips'].mean():.2f}")
    print(f"Missing values: {dataset.isna().sum().sum()}")


# 4. Separate features and target

X_train = train.drop(columns=["total_trips"])
y_train = train["total_trips"]

X_validation = validation.drop(columns=["total_trips"])
y_validation = validation["total_trips"]

X_test = test.drop(columns=["total_trips"])
y_test = test["total_trips"]


print("\n=== FEATURES AND TARGET SHAPES ===")

print(f"X_train: {X_train.shape}")
print(f"y_train: {y_train.shape}")

print(f"X_validation: {X_validation.shape}")
print(f"y_validation: {y_validation.shape}")

print(f"X_test: {X_test.shape}")
print(f"y_test: {y_test.shape}")


# 5. Export datasets

train.to_csv(DATA_DIR / "train.csv")
validation.to_csv(DATA_DIR / "validation.csv")
test.to_csv(DATA_DIR / "test.csv")

print("\nAll datasets exported successfully!")
