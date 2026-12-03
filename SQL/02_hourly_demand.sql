
SELECT
    EXTRACT(HOUR FROM tpep_pickup_datetime)
        AS pickup_hour,

    COUNT(*) AS total_trips,

    ROUND(
        100.0 * COUNT(*)
        / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage_of_trips

FROM read_parquet(
    'Data/Processed/yellow_taxi_2026_01_clean.parquet'
)

WHERE is_january_trip

GROUP BY pickup_hour

ORDER BY pickup_hour;
