
SELECT
    payment_type,

    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE total_amount > 0
    ) AS positive_amount_records,

    COUNT(*) FILTER (
        WHERE total_amount < 0
    ) AS negative_amount_records,

    ROUND(
        SUM(total_amount),
        2
    ) AS net_recorded_amount,

    ROUND(
        SUM(total_amount) FILTER (
            WHERE total_amount > 0
        ),
        2
    ) AS positive_amount_total,

    ROUND(
        AVG(total_amount) FILTER (
            WHERE total_amount > 0
        ),
        2
    ) AS avg_positive_amount,

    ROUND(
        AVG(tip_amount) FILTER (
            WHERE payment_type = 1
              AND total_amount > 0
        ),
        2
    ) AS avg_card_tip

FROM read_parquet(
    'Data/Processed/yellow_taxi_2026_01_clean.parquet'
)

WHERE is_january_trip

GROUP BY payment_type

ORDER BY total_records DESC;
