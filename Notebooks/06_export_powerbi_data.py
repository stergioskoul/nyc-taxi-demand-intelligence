
from pathlib import Path
import os
import duckdb

PROJECT_DIR = Path(__file__).resolve().parents[1]

SQL_DIR = PROJECT_DIR / "sql"
OUTPUT_DIR = PROJECT_DIR / "data" / "aggregated"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

os.chdir(PROJECT_DIR)

con = duckdb.connect()

exports = {
    "01_trip_quality_summary.sql": "trip_quality_summary.csv",
    "02_hourly_demand.sql": "hourly_demand.csv",
    "03_weekday_vs_weekend.sql": "weekday_vs_weekend.csv",
    "04_daily_demand.sql": "daily_demand.csv",
    "05_revenue_analysis.sql": "revenue_analysis.csv",
    "06_borough_demand.sql": "borough_demand.csv",
    "07_top_pickup_zones.sql": "top_pickup_zones.csv",
    "08_powerbi_fact_trips.sql": "fact_trips.csv",
    "09_powerbi_dim_date.sql": "dim_date.csv",
    "10_powerbi_dim_hour.sql": "dim_hour.csv",
    "11_powerbi_dim_zone.sql": "dim_zone.csv",
    "12_powerbi_dim_payment.sql": "dim_payment.csv"
}

print("\n=== POWER BI DATA EXPORT ===\n")

for sql_name, csv_name in exports.items():

    sql_path = SQL_DIR / sql_name
    output_path = OUTPUT_DIR / csv_name

    query = sql_path.read_text(encoding="utf-8")

    result = con.execute(query).df()

    result.to_csv(output_path, index=False)

    print(f"Exported: {csv_name}")
    print(f"Rows: {len(result):,}")
    print("-" * 40)

con.close()

print("\nAll datasets exported successfully!")
