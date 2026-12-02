
SELECT
    CAST(date_value AS DATE) AS pickup_date,

    EXTRACT(YEAR FROM date_value) AS year,

    EXTRACT(MONTH FROM date_value) AS month_number,

    MONTHNAME(date_value) AS month_name,

    EXTRACT(DAY FROM date_value) AS day_of_month,

    DAYNAME(date_value) AS day_name,

    EXTRACT(ISODOW FROM date_value) AS day_of_week,

    EXTRACT(WEEK FROM date_value) AS week_number,

    CASE
        WHEN EXTRACT(ISODOW FROM date_value) IN (6, 7)
        THEN 'Weekend'
        ELSE 'Weekday'
    END AS day_type

FROM generate_series(
    DATE '2026-01-01',
    DATE '2026-01-31',
    INTERVAL '1 day'
) AS dates(date_value)

ORDER BY pickup_date;
