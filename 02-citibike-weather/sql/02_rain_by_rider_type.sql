-- Does rain cost the same share of commuter and leisure trips?
-- Comparing averages alone would confuse rain with the weekend, so this
-- also splits weekday from weekend, and reports the percentage drop
-- against dry days of the same kind.

WITH daily AS (
    SELECT
        d.trip_date,
        d.member_rides,
        d.casual_rides,
        CASE
            WHEN w.precipitation_sum >= 1.0 THEN 'wet'
            ELSE 'dry'
        END AS day_type,
        CASE
            WHEN strftime(d.trip_date, '%a') IN ('Sat', 'Sun')
                THEN 'weekend'
            ELSE 'weekday'
        END AS day_kind
    FROM daily_rides AS d
    INNER JOIN weather AS w
        ON w.date = d.trip_date
),

grouped AS (
    SELECT
        day_kind,
        day_type,
        count(*) AS days,
        ROUND(avg(member_rides)) AS avg_member_rides,
        ROUND(avg(casual_rides)) AS avg_casual_rides,
        ROUND(avg(member_rides + casual_rides)) AS avg_total_rides
    FROM daily
    GROUP BY 1, 2
),

pivoted AS (
    SELECT
        day_kind,
        max(days) FILTER (WHERE day_type = 'dry') AS dry_days,
        max(days) FILTER (WHERE day_type = 'wet') AS wet_days,
        max(avg_member_rides) FILTER (WHERE day_type = 'dry')
            AS member_dry,
        max(avg_member_rides) FILTER (WHERE day_type = 'wet')
            AS member_wet,
        max(avg_casual_rides) FILTER (WHERE day_type = 'dry')
            AS casual_dry,
        max(avg_casual_rides) FILTER (WHERE day_type = 'wet')
            AS casual_wet,
        max(avg_total_rides) FILTER (WHERE day_type = 'dry')
            AS total_dry,
        max(avg_total_rides) FILTER (WHERE day_type = 'wet')
            AS total_wet
    FROM grouped
    GROUP BY 1
)

SELECT
    day_kind,
    dry_days,
    wet_days,
    member_dry,
    member_wet,
    casual_dry,
    casual_wet,
    total_dry,
    total_wet,
    ROUND(100.0 * (member_wet - member_dry) / member_dry, 1)
        AS member_pct_change,
    ROUND(100.0 * (casual_wet - casual_dry) / casual_dry, 1)
        AS casual_pct_change,
    ROUND(100.0 * (total_wet - total_dry) / total_dry, 1)
        AS total_pct_change
FROM pivoted
ORDER BY day_kind DESC;
