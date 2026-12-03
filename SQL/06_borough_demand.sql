
SELECT
    COALESCE(
        NULLIF(TRIM(z.Borough), ''),
        'Unknown'
    ) AS pickup_borough,

    COUNT(*) AS total_trips,

    ROUND(
        COUNT(*) * 100.0
        / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage_of_trips

FROM read_parquet(
    'Data/Processed/yellow_taxi_2026_01_clean.parquet'
) AS t

LEFT JOIN read_csv_auto(
    'Data/Raw/taxi_zone_lookup.csv'
) AS z

ON t.PULocationID = z.LocationID

WHERE t.is_january_trip

GROUP BY pickup_borough

ORDER BY total_trips DESC;
