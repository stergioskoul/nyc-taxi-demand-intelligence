
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "Data" / "Raw"
OUTPUT_DIR = PROJECT_DIR / "Data" / "forecasting"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Define expected monthly files
files = [
    RAW_DIR / f"yellow_tripdata_2025-{month:02d}.parquet"
    for month in range(1, 13)
]

files.append(RAW_DIR / "yellow_tripdata_2026-01.parquet")

# Validate file availability
for file in files:
    if not file.exists():
        raise FileNotFoundError(f"Missing file: {file.name}")

print(f"Found {len(files)} monthly datasets.")

con = duckdb.connect()

file_paths = [file.as_posix() for file in files]

query = """
SELECT
    DATE_TRUNC('hour', tpep_pickup_datetime)
        AS pickup_datetime,
    COUNT(*) AS total_trips

FROM read_parquet(?, union_by_name = true)

WHERE tpep_pickup_datetime >= TIMESTAMP '2025-01-01'
  AND tpep_pickup_datetime < TIMESTAMP '2026-02-01'

GROUP BY pickup_datetime
ORDER BY pickup_datetime
"""

df = con.execute(query, [file_paths]).df()

output_path = OUTPUT_DIR / "hourly_taxi_demand.csv"

df.to_csv(output_path, index=False)

print("\n=== FORECASTING DATASET ===")
print(df.head(10).to_string(index=False))

print("\n=== DATASET SUMMARY ===")
print(f"Hourly observations: {len(df):,}")
print(f"Total trips: {df['total_trips'].sum():,}")
print(f"Start date: {df['pickup_datetime'].min()}")
print(f"End date: {df['pickup_datetime'].max()}")

print("\n=== DESCRIPTIVE STATISTICS ===")
print(df["total_trips"].describe())

print(f"\nDataset saved to: {output_path}")

con.close()
