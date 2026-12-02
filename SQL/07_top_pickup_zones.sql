
SELECT
    t.PULocationID AS location_id,

    COALESCE(
        NULLIF(TRIM(z.Borough), ''),
        'Unknown'
    ) AS borough,

    COALESCE(
        NULLIF(TRIM(z.Zone), ''),
        'Unknown'
    ) AS pickup_zone,

    COUNT(*) AS total_pickups,

    ROUND(
        COUNT(*) * 100.0
        / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage_of_all_pickups

FROM read_parquet(
    'data/processed/yellow_taxi_2026_01_clean.parquet'
) AS t

LEFT JOIN read_csv_auto(
    'data/raw/taxi_zone_lookup.csv'
) AS z

ON t.PULocationID = z.LocationID

WHERE t.is_january_trip

GROUP BY
    t.PULocationID,
    borough,
    pickup_zone

ORDER BY total_pickups DESC

LIMIT 10;
