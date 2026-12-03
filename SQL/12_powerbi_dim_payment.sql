
SELECT
    payment_type,

    CASE payment_type
        WHEN 0 THEN 'Flex Fare'
        WHEN 1 THEN 'Credit Card'
        WHEN 2 THEN 'Cash'
        WHEN 3 THEN 'No Charge'
        WHEN 4 THEN 'Dispute'
        WHEN 5 THEN 'Unknown'
        WHEN 6 THEN 'Voided Trip'
        ELSE 'Unclassified'
    END AS payment_name

FROM (
    SELECT DISTINCT payment_type

    FROM read_parquet(
        'Data/Processed/yellow_taxi_2026_01_clean.parquet'
    )

    WHERE is_january_trip
) AS payments

ORDER BY payment_type;
