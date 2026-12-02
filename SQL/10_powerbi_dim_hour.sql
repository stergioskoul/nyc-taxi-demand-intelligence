
SELECT
    hour_value AS pickup_hour,

    LPAD(
        CAST(hour_value AS VARCHAR),
        2,
        '0'
    ) || ':00' AS hour_label,

    CASE
        WHEN hour_value BETWEEN 0 AND 5
            THEN 'Night'
        WHEN hour_value BETWEEN 6 AND 11
            THEN 'Morning'
        WHEN hour_value BETWEEN 12 AND 17
            THEN 'Afternoon'
        ELSE 'Evening'
    END AS day_period,

    CASE
        WHEN hour_value BETWEEN 0 AND 5 THEN 1
        WHEN hour_value BETWEEN 6 AND 11 THEN 2
        WHEN hour_value BETWEEN 12 AND 17 THEN 3
        ELSE 4
    END AS period_order

FROM generate_series(0, 23) AS hours(hour_value)

ORDER BY pickup_hour;
