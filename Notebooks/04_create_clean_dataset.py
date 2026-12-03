
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_DIR / "Data" / "Raw"
PROCESSED_DIR = PROJECT_DIR / "Data" / "Processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

taxi_path = RAW_DIR / "yellow_tripdata_2026-01.parquet"
output_path = PROCESSED_DIR / "yellow_taxi_2026_01_clean.parquet"

con = duckdb.connect()

# Paths are controlled locally by this project.
source = taxi_path.as_posix().replace("'", "''")
destination = output_path.as_posix().replace("'", "''")

query = f"""
COPY (
    WITH enriched AS (
        SELECT
            *,
            date_diff(
                'second',
                tpep_pickup_datetime,
                tpep_dropoff_datetime
            ) AS duration_seconds
        FROM read_parquet('{source}')
    )
    SELECT
        *,

        tpep_pickup_datetime >= TIMESTAMP '2026-01-01'
        AND tpep_pickup_datetime < TIMESTAMP '2026-02-01'
            AS is_january_trip,

        trip_distance > 0
        AND trip_distance <= 1000
            AS is_valid_distance,

        duration_seconds > 0
            AS is_valid_duration,

        passenger_count IS NULL
            AS has_missing_passenger_count,

        total_amount < 0
            AS has_negative_total_amount,

        trip_distance > 1000
            AS has_extreme_distance

    FROM enriched
)
TO '{destination}'
(FORMAT PARQUET, COMPRESSION ZSTD);
"""

con.execute(query)

print("Processed dataset created successfully!")
print("Saved to:", output_path)

print("\n=== PROCESSED DATASET SUMMARY ===")

result = con.execute("""
    SELECT
        COUNT(*) AS total_rows,
        COUNT(*) FILTER (
            WHERE is_january_trip
        ) AS january_rows,
        COUNT(*) FILTER (
            WHERE is_valid_distance
        ) AS valid_distance_rows,
        COUNT(*) FILTER (
            WHERE is_valid_duration
        ) AS valid_duration_rows,
        COUNT(*) FILTER (
            WHERE has_extreme_distance
        ) AS extreme_distance_rows
    FROM read_parquet(?)
""", [str(output_path)]).df()

print(result.to_string(index=False))

con.close()
