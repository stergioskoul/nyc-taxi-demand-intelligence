
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "Data" / "Raw"

taxi_path = DATA_DIR / "yellow_tripdata_2026-01.parquet"
zones_path = DATA_DIR / "taxi_zone_lookup.csv"

con = duckdb.connect()

# Create views pointing to our original datasets

# Register the files as DuckDB views
taxi_file = taxi_path.as_posix().replace("'", "''")
zones_file = zones_path.as_posix().replace("'", "''")

con.execute(f"""
    CREATE VIEW taxi AS
    SELECT * FROM read_parquet('{taxi_file}')
""")

con.execute(f"""
    CREATE VIEW zones AS
    SELECT * FROM read_csv_auto('{zones_file}')
""")

print("\n=== DATE RANGE ===")

print(con.execute("""
    SELECT
        MIN(tpep_pickup_datetime) AS earliest_pickup,
        MAX(tpep_pickup_datetime) AS latest_pickup,
        MIN(tpep_dropoff_datetime) AS earliest_dropoff,
        MAX(tpep_dropoff_datetime) AS latest_dropoff
    FROM taxi
""").df().to_string(index=False))

print("\n=== DATA QUALITY ===")

print(con.execute("""
    SELECT
        COUNT(*) AS total_trips,

        COUNT(*) FILTER (
            WHERE tpep_pickup_datetime IS NULL
               OR tpep_dropoff_datetime IS NULL
        ) AS missing_timestamps,

        COUNT(*) FILTER (
            WHERE passenger_count IS NULL
        ) AS missing_passenger_count,

        COUNT(*) FILTER (
            WHERE passenger_count = 0
        ) AS zero_passenger_count,

        COUNT(*) FILTER (
            WHERE trip_distance IS NULL
        ) AS missing_distance,

        COUNT(*) FILTER (
            WHERE trip_distance <= 0
        ) AS non_positive_distance,

        COUNT(*) FILTER (
            WHERE tpep_dropoff_datetime
                < tpep_pickup_datetime
        ) AS negative_duration,

        COUNT(*) FILTER (
            WHERE total_amount < 0
        ) AS negative_total_amount,

        COUNT(*) FILTER (
            WHERE total_amount IS NULL
        ) AS missing_total_amount,

        COUNT(*) FILTER (
            WHERE PULocationID IS NULL
               OR DOLocationID IS NULL
        ) AS missing_location_ids

    FROM taxi
""").df().to_string(index=False))

print("\n=== TRIP DISTANCE & AMOUNT ===")

print(con.execute("""
    SELECT
        ROUND(AVG(trip_distance), 2) AS avg_distance_miles,
        ROUND(MAX(trip_distance), 2) AS max_distance_miles,
        ROUND(AVG(total_amount), 2) AS avg_total_amount,
        ROUND(MAX(total_amount), 2) AS max_total_amount
    FROM taxi
""").df().to_string(index=False))

print("\n=== LOCATION LOOKUP QUALITY ===")

print(con.execute("""
    SELECT
        COUNT(*) AS total_zones,
        COUNT(*) FILTER (
            WHERE Borough IS NULL
               OR Zone IS NULL
               OR service_zone IS NULL
        ) AS zones_with_missing_values,
        COUNT(DISTINCT LocationID) AS unique_location_ids
    FROM zones
""").df().to_string(index=False))

con.close()
