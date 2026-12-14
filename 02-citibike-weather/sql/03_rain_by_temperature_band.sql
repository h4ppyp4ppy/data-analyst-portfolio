-- Does rain cut rides after we remove the effect of temperature?
-- Wet days can be cooler than dry days. This compares wet and dry days
-- only inside the same temperature band, so temperature cannot explain
-- the difference.
--
-- Bands: under 18 C, 18 to 24 C, 24 C and above (daily mean
-- temperature). Every band holds at least four wet days of each day
-- kind, so each comparison has real data behind it.

WITH daily AS (
    SELECT
        d.trip_date,
        d.member_rides,
        d.casual_rides,
        d.member_rides + d.casual_rides AS total_rides,
        CASE
            WHEN w.precipitation_sum >= 1.0 THEN 'wet'
            ELSE 'dry'
        END AS day_type,
        CASE
            WHEN strftime(d.trip_date, '%a') IN ('Sat', 'Sun')
                THEN 'weekend'
            ELSE 'weekday'
        END AS day_kind,
        CASE
            WHEN w.temperature_2m_mean < 18 THEN 1
            WHEN w.temperature_2m_mean < 24 THEN 2
            ELSE 3
        END AS band_order
    FROM daily_rides AS d
    INNER JOIN weather AS w
        ON w.date = d.trip_date
),

cells AS (
    SELECT
        day_kind,
        band_order,
        count(*) FILTER (WHERE day_type = 'dry') AS dry_days,
        count(*) FILTER (WHERE day_type = 'wet') AS wet_days,
        avg(member_rides) FILTER (WHERE day_type = 'dry') AS member_dry,
        avg(member_rides) FILTER (WHERE day_type = 'wet') AS member_wet,
        avg(casual_rides) FILTER (WHERE day_type = 'dry') AS casual_dry,
        avg(casual_rides) FILTER (WHERE day_type = 'wet') AS casual_wet,
        avg(total_rides) FILTER (WHERE day_type = 'dry') AS total_dry,
        avg(total_rides) FILTER (WHERE day_type = 'wet') AS total_wet
    FROM daily
    GROUP BY 1, 2
)

SELECT
    day_kind,
    CASE band_order
        WHEN 1 THEN 'under 18 C'
        WHEN 2 THEN '18 to 24 C'
        ELSE '24 C and above'
    END AS temp_band,
    dry_days,
    wet_days,
    ROUND(member_dry) AS member_dry,
    ROUND(member_wet) AS member_wet,
    ROUND(casual_dry) AS casual_dry,
    ROUND(casual_wet) AS casual_wet,
    ROUND(total_dry) AS total_dry,
    ROUND(total_wet) AS total_wet,
    ROUND(100.0 * (member_wet - member_dry) / member_dry, 1)
        AS member_pct_change,
    ROUND(100.0 * (casual_wet - casual_dry) / casual_dry, 1)
        AS casual_pct_change,
    ROUND(100.0 * (total_wet - total_dry) / total_dry, 1)
        AS total_pct_change
FROM cells
ORDER BY day_kind DESC, band_order;
