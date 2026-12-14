-- Does rain cost the same share of e-bike and classic-bike rides?
--
-- The city runs two kinds of bike: classic bikes and pedal-assist e-bikes.
-- E-bikes cost more per minute, so a wet-day drop could be a price effect
-- as much as a rain effect. This query compares both kinds.
--
-- Rides grow through the season, so a plain wet-day average would mix the
-- rain effect with that growth. The query compares wet days only with dry
-- days in the same month:
--
--   expected wet rides per day = dry rides in the month / dry days in
--                                the month
--
-- The result is averaged over the six months, weighted by the wet days in
-- each month. Weekdays and weekends are shown apart because the two day
-- kinds have different trip patterns.
--
--   pct_change = 0    the bike kind did as well on wet days as on dry days
--                     in the same month
--   pct_change < 0    the bike kind lost rides to the rain

WITH daily AS (
    SELECT
        CAST(started_at AS DATE) AS trip_date,
        count(*) FILTER (WHERE rideable_type = 'classic_bike')
            AS classic_rides,
        count(*) FILTER (WHERE rideable_type = 'electric_bike')
            AS electric_rides
    FROM trips
    GROUP BY 1
),

labelled AS (
    SELECT
        d.trip_date,
        d.classic_rides,
        d.electric_rides,
        CASE
            WHEN w.precipitation_sum >= 1.0 THEN 1
            ELSE 0
        END AS wet,
        CASE
            WHEN strftime(d.trip_date, '%a') IN ('Sat', 'Sun')
                THEN 'weekend'
            ELSE 'weekday'
        END AS day_kind,
        strftime(d.trip_date, '%Y-%m') AS month
    FROM daily AS d
    INNER JOIN weather AS w
        ON w.date = d.trip_date
),

monthly AS (
    SELECT
        month,
        day_kind,
        wet,
        count(*) AS n_days,
        avg(classic_rides) AS classic_avg,
        avg(electric_rides) AS electric_avg
    FROM labelled
    GROUP BY 1, 2, 3
),

paired AS (
    SELECT
        month,
        day_kind,
        max(n_days) FILTER (WHERE wet = 1) AS wet_days,
        max(classic_avg) FILTER (WHERE wet = 0) AS classic_dry,
        max(classic_avg) FILTER (WHERE wet = 1) AS classic_wet,
        max(electric_avg) FILTER (WHERE wet = 0) AS electric_dry,
        max(electric_avg) FILTER (WHERE wet = 1) AS electric_wet
    FROM monthly
    GROUP BY 1, 2
),

by_day_kind AS (
    SELECT
        day_kind,
        sum(wet_days) AS wet_days,
        sum(classic_wet * wet_days) AS classic_wet_sum,
        sum(classic_dry * wet_days) AS classic_dry_sum,
        sum(electric_wet * wet_days) AS electric_wet_sum,
        sum(electric_dry * wet_days) AS electric_dry_sum
    FROM paired
    GROUP BY 1
),

totals AS (
    SELECT
        'total' AS day_kind,
        sum(wet_days) AS wet_days,
        sum(classic_wet_sum) AS classic_wet_sum,
        sum(classic_dry_sum) AS classic_dry_sum,
        sum(electric_wet_sum) AS electric_wet_sum,
        sum(electric_dry_sum) AS electric_dry_sum
    FROM by_day_kind
),

combined AS (
    SELECT * FROM by_day_kind
    UNION ALL
    SELECT * FROM totals
)

SELECT
    day_kind,
    CAST(wet_days AS INTEGER) AS wet_days,
    ROUND(classic_dry_sum / wet_days) AS classic_dry_per_day,
    ROUND(classic_wet_sum / wet_days) AS classic_wet_per_day,
    ROUND(100.0 * (classic_wet_sum - classic_dry_sum) / classic_dry_sum, 1)
        AS classic_pct_change,
    ROUND(electric_dry_sum / wet_days) AS electric_dry_per_day,
    ROUND(electric_wet_sum / wet_days) AS electric_wet_per_day,
    ROUND(100.0 * (electric_wet_sum - electric_dry_sum) / electric_dry_sum, 1)
        AS electric_pct_change,
    ROUND(
        100.0 * ((electric_wet_sum - electric_dry_sum) / electric_dry_sum
               - (classic_wet_sum - classic_dry_sum) / classic_dry_sum),
        1
    ) AS gap_points
FROM combined
ORDER BY
    CASE day_kind
        WHEN 'weekday' THEN 1
        WHEN 'weekend' THEN 2
        ELSE 3
    END;
