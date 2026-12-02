
SELECT
    LocationID AS location_id,

    COALESCE(
        NULLIF(TRIM(Borough), ''),
        'Unknown'
    ) AS borough,

    COALESCE(
        NULLIF(TRIM(Zone), ''),
        'Unknown'
    ) AS zone_name,

    COALESCE(
        NULLIF(TRIM(service_zone), ''),
        'Unknown'
    ) AS service_zone

FROM read_csv_auto(
    'data/raw/taxi_zone_lookup.csv'
)

ORDER BY location_id;
