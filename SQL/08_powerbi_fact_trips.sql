
SELECT
    CAST(tpep_pickup_datetime AS DATE)
        AS pickup_date,

    EXTRACT(HOUR FROM tpep_pickup_datetime)
        AS pickup_hour,

    PULocationID AS location_id,

    payment_type,

    COUNT(*) AS trip_count,

    SUM(total_amount) AS net_recorded_amount,

    SUM(
        CASE
            WHEN total_amount > 0
            THEN total_amount
            ELSE 0
        END
    ) AS positive_amount_total,

    COUNT(*) FILTER (
        WHERE total_amount > 0
    ) AS positive_amount_count,

    COUNT(*) FILTER (
        WHERE total_amount < 0
    ) AS negative_amount_count,

    COUNT(*) FILTER (
        WHERE is_valid_distance
          AND is_valid_duration
    ) AS valid_trip_count,

    SUM(trip_distance) FILTER (
        WHERE is_valid_distance
          AND is_valid_duration
    ) AS valid_distance_sum,

    SUM(duration_seconds) FILTER (
        WHERE is_valid_distance
          AND is_valid_duration
    ) AS valid_duration_sum,

    SUM(tip_amount) FILTER (
        WHERE payment_type = 1
          AND total_amount > 0
    ) AS card_tip_sum,

    COUNT(tip_amount) FILTER (
        WHERE payment_type = 1
          AND total_amount > 0
    ) AS card_tip_count

FROM read_parquet(
    'data/processed/yellow_taxi_2026_01_clean.parquet'
)

WHERE is_january_trip

GROUP BY
    pickup_date,
    pickup_hour,
    location_id,
    payment_type

ORDER BY
    pickup_date,
    pickup_hour,
    location_id,
    payment_type;
