
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from pandas.plotting import autocorrelation_plot

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_DIR
    / "Data"
    / "forecasting"
    / "hourly_taxi_demand.csv"
)

OUTPUT_DIR = PROJECT_DIR / "Reports" / "forecasting"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    DATA_PATH,
    parse_dates=["pickup_datetime"]
)

df = df.set_index("pickup_datetime").sort_index()

# 1. Daily trip volume and rolling average

daily = df["total_trips"].resample("D").sum()

rolling_average = daily.rolling(window=7).mean()

fig, ax = plt.subplots(figsize=(15, 5))

ax.plot(
    daily,
    alpha=0.45,
    label="Daily trips"
)

ax.plot(
    rolling_average,
    linewidth=2,
    label="7-day rolling average"
)

ax.set_title("NYC Yellow Taxi - Daily Trip Volume")
ax.set_xlabel("Date")
ax.set_ylabel("Total Trips")
ax.legend()
ax.grid(alpha=0.2)

fig.tight_layout()
fig.savefig(OUTPUT_DIR / "01_daily_demand.png", dpi=150)
plt.show()
plt.close(fig)


# 2. Average hourly demand

hourly = df.groupby(df.index.hour)["total_trips"].mean()

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    hourly.index,
    hourly.values,
    marker="o"
)

ax.set_title("Average Trip Volume by Hour")
ax.set_xlabel("Hour of Day")
ax.set_ylabel("Average Trips")
ax.set_xticks(range(24))
ax.grid(alpha=0.2)

fig.tight_layout()
fig.savefig(OUTPUT_DIR / "02_hourly_pattern.png", dpi=150)
plt.show()
plt.close(fig)


# 3. Average demand by day of week

weekly = df.groupby(df.index.day_of_week)["total_trips"].mean()

day_names = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

fig, ax = plt.subplots(figsize=(12, 5))

ax.bar(day_names, weekly.reindex(range(7)).values)

ax.set_title("Average Hourly Trips by Day of Week")
ax.set_ylabel("Average Hourly Trips")
ax.grid(axis="y", alpha=0.2)

fig.tight_layout()
fig.savefig(OUTPUT_DIR / "03_weekly_pattern.png", dpi=150)
plt.show()
plt.close(fig)


# 4. Autocorrelation

fig, ax = plt.subplots(figsize=(14, 5))

autocorrelation_plot(df["total_trips"], ax=ax)

ax.set_xlim(0, 336)
ax.set_title("Hourly Demand Autocorrelation")
ax.set_xlabel("Lag (observations)")

fig.tight_layout()
fig.savefig(OUTPUT_DIR / "04_autocorrelation.png", dpi=150)
plt.show()
plt.close(fig)


# 5. Selected calendar-hour autocorrelation values

print("\n=== AUTOCORRELATION ===")

regular_series = df["total_trips"].asfreq("h")

for lag in [1, 2, 3, 12, 24, 48, 72, 168, 336]:

    correlation = regular_series.autocorr(lag=lag)

    print(f"Lag {lag:>3} hours: {correlation:.4f}")


print(f"\nCharts saved to: {OUTPUT_DIR}")
