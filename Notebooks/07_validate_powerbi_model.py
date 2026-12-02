
from pathlib import Path
import os
import duckdb

PROJECT_DIR = Path(__file__).resolve().parents[1]

os.chdir(PROJECT_DIR)

con = duckdb.connect()

tables = [
    "fact_trips",
    "dim_date",
    "dim_hour",
    "dim_zone",
    "dim_payment"
]

for table in tables:
    con.execute(f"""
        CREATE VIEW {table} AS
        SELECT *
        FROM read_csv_auto(
            'data/aggregated/{table}.csv'
        )
    """)


# 1. DATA RECONCILIATION

print("\n=== DATA RECONCILIATION ===\n")

query = """
SELECT
    COUNT(*) AS fact_rows,
    SUM(trip_count) AS represented_trips,
    ROUND(SUM(net_recorded_amount), 2)
        AS net_recorded_amount,
    SUM(valid_trip_count) AS valid_trips
FROM fact_trips
"""

print(con.execute(query).df().to_string(index=False))


# 2. DIMENSION KEY UNIQUENESS

print("\n=== DIMENSION KEY UNIQUENESS ===\n")

dimensions = {
    "dim_date": "pickup_date",
    "dim_hour": "pickup_hour",
    "dim_zone": "location_id",
    "dim_payment": "payment_type"
}

for table, key in dimensions.items():

    query = f"""
        SELECT
            COUNT(*) AS total_rows,
            COUNT(DISTINCT {key}) AS unique_keys,
            COUNT(*) FILTER (
                WHERE {key} IS NULL
            ) AS null_keys
        FROM {table}
    """

    print(f"\n{table}")
    print(con.execute(query).df().to_string(index=False))


# 3. REFERENTIAL INTEGRITY

print("\n=== REFERENTIAL INTEGRITY ===\n")

for table, key in dimensions.items():

    query = f"""
        SELECT
            COUNT(*) AS unmatched_fact_rows,
            COALESCE(SUM(f.trip_count), 0)
                AS unmatched_trips
        FROM fact_trips AS f
        LEFT JOIN {table} AS d
            ON f.{key} = d.{key}
        WHERE d.{key} IS NULL
    """

    print(f"\n{table}")
    print(con.execute(query).df().to_string(index=False))

con.close()
