
SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE is_january_trip
    ) AS january_records,

    COUNT(*) FILTER (
        WHERE is_january_trip
          AND is_valid_distance
          AND is_valid_duration
    ) AS valid_trip_records,

    COUNT(*) FILTER (
        WHERE is_january_trip
          AND (
              NOT is_valid_distance
              OR NOT is_valid_duration
          )
    ) AS flagged_january_records

FROM read_parquet(
    'Data/Processed/yellow_taxi_2026_01_clean.parquet'
);
