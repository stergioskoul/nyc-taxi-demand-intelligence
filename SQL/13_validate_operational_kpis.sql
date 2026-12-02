SELECT
    ROUND(AVG(trip_distance), 2)
        AS avg_trip_distance_miles,

    ROUND(AVG(duration_seconds) / 60.0, 2)
        AS avg_trip_duration_minutes

FROM read_parquet(
    'data/processed/yellow_taxi_2026_01_clean.parquet'
)

WHERE is_january_trip
    AND is_valid_distance
    AND is_valid_duration;