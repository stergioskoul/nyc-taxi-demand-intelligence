
from pathlib import Path
import duckdb

PROJECT_DIR = Path(__file__).resolve().parents[1]
#SQL_FILE = PROJECT_DIR / "SQL" / "01_trip_quality_summary.sql"
#SQL_FILE = PROJECT_DIR / "SQL" / "02_hourly_demand.sql"
#SQL_FILE = PROJECT_DIR / "SQL" / "03_weekday_vs_weekend.sql"
#SQL_FILE = PROJECT_DIR / "SQL" / "04_daily_demand.sql"
#SQL_FILE = PROJECT_DIR / "SQL" / "05_revenue_analysis.sql"
#SQL_FILE = PROJECT_DIR / "SQL" / "06_borough_demand.sql"
#SQL_FILE = PROJECT_DIR / "SQL" / "07_top_pickup_zones.sql"
SQL_FILE = PROJECT_DIR / "SQL" / "13_validate_operational_kpis.sql"



query = SQL_FILE.read_text(encoding="utf-8")

con = duckdb.connect()

# Run from project root so relative paths in SQL resolve
import os
os.chdir(PROJECT_DIR)

result = con.execute(query).df()

print("\n=== TRIP QUALITY SUMMARY ===")
print(result.to_string(index=False))

con.close()
