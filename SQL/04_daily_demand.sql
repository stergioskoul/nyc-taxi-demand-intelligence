
SELECT
    CAST(tpep_pickup_datetime AS DATE) AS pickup_date,

    DAYNAME(tpep_pickup_datetime) AS day_name,

    COUNT(*) AS total_trips,

    ROUND(
        COUNT(*) * 100.0
        / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage_of_month

FROM read_parquet(
    'data/processed/yellow_taxi_2026_01_clean.parquet'
)

WHERE is_january_trip

GROUP BY
    pickup_date,
    day_name

ORDER BY pickup_date;
