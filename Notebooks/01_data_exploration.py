
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq

# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "Data" / "Raw"

taxi_path = DATA_DIR / "yellow_tripdata_2026-01.parquet"
zones_path = DATA_DIR / "taxi_zone_lookup.csv"

# Read Parquet metadata without loading all trips
parquet_file = pq.ParquetFile(taxi_path)

print("=== TAXI DATASET ===")
print("Number of rows:", parquet_file.metadata.num_rows)
print("Number of columns:", len(parquet_file.schema_arrow.names))

print("\nColumns and data types:")
print(parquet_file.schema_arrow)

# Load only a small sample for initial inspection
first_batch = next(parquet_file.iter_batches(batch_size=5))
taxi_sample = first_batch.to_pandas()

print("\nFirst 5 taxi records:")
print(taxi_sample.to_string())

# Load taxi zone lookup table
zones = pd.read_csv(zones_path)

print("\n=== TAXI ZONES ===")
print("Shape:", zones.shape)
print("\nFirst 5 rows:")
print(zones.head().to_string())

print("\nMissing values in zone lookup:")
print(zones.isna().sum())
