-- Does the e-bike and classic-bike gap survive a split of the season?
--
-- The main query (06) shows e-bike rides fall less than classic-bike rides
-- on wet days. Two easy explanations must be ruled out:
--
--   1. riders, not bikes: casual riders may use e-bikes more, and casual
--      riders drop more on wet days. So compare inside member rides and
--      inside casual rides.
--   2. time: April to June is wetter and cooler than July to September.
--      So repeat the same sum on each half of the season.
--
-- The method is the one in 06: wet days are compared only with dry days
-- in the same month, and months are weighted by their wet days.
--
-- The two slices need separate daily tables. A rider-type slice sums one
-- month once per rider type. A season slice must sum that month once, not
-- once per rider type.

WITH daily AS (
    SELECT
        CAST(started_at AS DATE) AS trip_date,
        member_casual,
        count(*) FILTER (WHERE rideable_type = 'classic_bike')
            AS classic_rides,
        count(*) FILTER (WHERE rideable_type = 'electric_bike')
            AS electric_rides
    FROM trips
    GROUP BY 1, 2
),

labelled AS (
    SELECT
        d.trip_date,
        d.member_casual,
        d.classic_rides,
        d.electric_rides,
        CASE
            WHEN w.precipitation_sum >= 1.0 THEN 1
            ELSE 0
        END AS wet,
        strftime(d.trip_date, '%Y-%m') AS month,
        CASE
            WHEN d.trip_date < DATE '2025-07-01' THEN 'first_half'
            ELSE 'second_half'
        END AS season_half
    FROM daily AS d
    INNER JOIN weather AS w
        ON w.date = d.trip_date
),

monthly_rider AS (
    SELECT
        member_casual,
        month,
        wet,
        count(DISTINCT trip_date) AS n_days,
        avg(classic_rides) AS classic_avg,
        avg(electric_rides) AS electric_avg
    FROM labelled
    GROUP BY 1, 2, 3
),

monthly_half AS (
    SELECT
        season_half,
        month,
        wet,
        count(DISTINCT trip_date) AS n_days,
        avg(classic_rides) AS classic_avg,
        avg(electric_rides) AS electric_avg
    FROM labelled
    GROUP BY 1, 2, 3
),

paired_rider AS (
    SELECT
        member_casual AS slice,
        month,
        max(n_days) FILTER (WHERE wet = 1) AS wet_days,
        max(classic_avg) FILTER (WHERE wet = 0) AS classic_dry,
        max(classic_avg) FILTER (WHERE wet = 1) AS classic_wet,
        max(electric_avg) FILTER (WHERE wet = 0) AS electric_dry,
        max(electric_avg) FILTER (WHERE wet = 1) AS electric_wet
    FROM monthly_rider
    GROUP BY 1, 2
),

paired_half AS (
    SELECT
        season_half AS slice,
        month,
        max(n_days) FILTER (WHERE wet = 1) AS wet_days,
        max(classic_avg) FILTER (WHERE wet = 0) AS classic_dry,
        max(classic_avg) FILTER (WHERE wet = 1) AS classic_wet,
        max(electric_avg) FILTER (WHERE wet = 0) AS electric_dry,
        max(electric_avg) FILTER (WHERE wet = 1) AS electric_wet
    FROM monthly_half
    GROUP BY 1, 2
),

slices AS (
    SELECT * FROM paired_rider
    UNION ALL
    SELECT * FROM paired_half
),

weighted AS (
    SELECT
        slice,
        sum(wet_days) AS wet_days,
        sum(classic_wet * wet_days) AS classic_wet_sum,
        sum(classic_dry * wet_days) AS classic_dry_sum,
        sum(electric_wet * wet_days) AS electric_wet_sum,
        sum(electric_dry * wet_days) AS electric_dry_sum
    FROM slices
    GROUP BY 1
)

SELECT
    slice,
    CAST(wet_days AS INTEGER) AS wet_days,
    ROUND(100.0 * (classic_wet_sum - classic_dry_sum) / classic_dry_sum, 1)
        AS classic_pct_change,
    ROUND(100.0 * (electric_wet_sum - electric_dry_sum) / electric_dry_sum, 1)
        AS electric_pct_change,
    ROUND(
        100.0 * ((electric_wet_sum - electric_dry_sum) / electric_dry_sum
               - (classic_wet_sum - classic_dry_sum) / classic_dry_sum),
        1
    ) AS gap_points
FROM weighted
ORDER BY slice;
