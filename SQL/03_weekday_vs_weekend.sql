
WITH hourly_demand AS (
    SELECT
        CAST(tpep_pickup_datetime AS DATE) AS pickup_date,

        EXTRACT(HOUR FROM tpep_pickup_datetime)
            AS pickup_hour,

        CASE
            WHEN EXTRACT(
                ISODOW FROM tpep_pickup_datetime
            ) IN (6, 7)
            THEN 'Weekend'
            ELSE 'Weekday'
        END AS day_type,

        COUNT(*) AS trips

    FROM read_parquet(
        'data/processed/yellow_taxi_2026_01_clean.parquet'
    )

    WHERE is_january_trip

    GROUP BY
        pickup_date,
        pickup_hour,
        day_type
)

SELECT
    day_type,
    pickup_hour,

    ROUND(AVG(trips), 2) AS avg_trips_per_hour,

    SUM(trips) AS total_trips

FROM hourly_demand

GROUP BY day_type, pickup_hour

ORDER BY day_type, pickup_hour;
