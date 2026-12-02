
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"

taxi_path = (DATA_DIR / "yellow_tripdata_2026-01.parquet").as_posix()
zones_path = DATA_DIR / "taxi_zone_lookup.csv"

con = duckdb.connect()

# 1. Records outside January 2026
print("\n=== DATE VALIDATION ===")

print(con.execute("""
    SELECT
        COUNT(*) AS total,
        COUNT(*) FILTER (
            WHERE tpep_pickup_datetime < '2026-01-01'
               OR tpep_pickup_datetime >= '2026-02-01'
        ) AS outside_january
    FROM read_parquet(?)
""", [taxi_path]).df().to_string(index=False))

# 2. Passenger count by vendor
print("\n=== MISSING PASSENGERS BY VENDOR ===")

print(con.execute("""
    SELECT
        VendorID,
        COUNT(*) AS total_trips,
        COUNT(*) FILTER (
            WHERE passenger_count IS NULL
        ) AS missing_passengers,
        ROUND(
            100.0 * COUNT(*) FILTER (
                WHERE passenger_count IS NULL
            ) / COUNT(*), 2
        ) AS missing_pct
    FROM read_parquet(?)
    GROUP BY VendorID
    ORDER BY VendorID
""", [taxi_path]).df().to_string(index=False))

# 3. Distance distribution
print("\n=== DISTANCE DISTRIBUTION ===")

print(con.execute("""
    SELECT
        MIN(trip_distance) AS min_distance,
        MEDIAN(trip_distance) AS median_distance,
        QUANTILE_CONT(trip_distance, 0.95) AS p95_distance,
        QUANTILE_CONT(trip_distance, 0.99) AS p99_distance,
        MAX(trip_distance) AS max_distance,
        COUNT(*) FILTER (
            WHERE trip_distance = 0
        ) AS zero_distance,
        COUNT(*) FILTER (
            WHERE trip_distance < 0
        ) AS negative_distance
    FROM read_parquet(?)
""", [taxi_path]).df().to_string(index=False))

# 4. Negative amounts by payment type
print("\n=== NEGATIVE AMOUNTS BY PAYMENT TYPE ===")

print(con.execute("""
    SELECT
        payment_type,
        COUNT(*) AS negative_trips,
        ROUND(AVG(total_amount), 2) AS avg_negative_amount
    FROM read_parquet(?)
    WHERE total_amount < 0
    GROUP BY payment_type
    ORDER BY negative_trips DESC
""", [taxi_path]).df().to_string(index=False))

# 5. Largest recorded distances
print("\n=== TOP 10 LARGEST DISTANCES ===")

print(con.execute("""
    SELECT
        tpep_pickup_datetime,
        tpep_dropoff_datetime,
        trip_distance,
        fare_amount,
        total_amount,
        PULocationID,
        DOLocationID
    FROM read_parquet(?)
    ORDER BY trip_distance DESC
    LIMIT 10
""", [taxi_path]).df().to_string(index=False))

# 6. Inspect missing lookup fields using pandas
print("\n=== LOOKUP MISSING VALUES ===")

import pandas as pd

zones = pd.read_csv(zones_path)

print(
    zones[zones.isna().any(axis=1)]
    .to_string(index=False)
)


print("\n=== DISTANCE AND DURATION CHECKS ===")

print(con.execute("""
    WITH trips AS (
        SELECT
            trip_distance,
            date_diff(
                'minute',
                tpep_pickup_datetime,
                tpep_dropoff_datetime
            ) AS duration_minutes
        FROM read_parquet(?)
    )
    SELECT
        COUNT(*) FILTER (
            WHERE trip_distance > 30
        ) AS distance_over_30,

        COUNT(*) FILTER (
            WHERE trip_distance > 100
        ) AS distance_over_100,

        COUNT(*) FILTER (
            WHERE trip_distance > 1000
        ) AS distance_over_1000,

        COUNT(*) FILTER (
            WHERE duration_minutes = 0
        ) AS zero_minute_duration,

        COUNT(*) FILTER (
            WHERE duration_minutes > 180
        ) AS duration_over_3_hours,

        COUNT(*) FILTER (
            WHERE duration_minutes < 0
        ) AS negative_duration_minutes

    FROM trips
""", [taxi_path]).df().to_string(index=False))


con.close()
