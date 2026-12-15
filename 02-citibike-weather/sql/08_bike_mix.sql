-- How much of the riding is on an e-bike?
--
-- Finding 03 shows that rain costs classic bikes more rides than e-bikes.
-- That raises a follow-up: does the mix of bikes change on wet days? If
-- e-bikes take a much larger share when it rains, then a city-wide figure
-- would be a mix effect, not a rain effect.
--
-- This query gives the e-bike share five ways: over the whole season, inside
-- member trips, inside casual trips, and for dry and wet days. The dry and
-- wet figures use the same month matching as 06_rain_by_bike_type.sql, so
-- the season growth does not sit inside the difference:
--
--   share for a month = e-bike rides in the month / all rides in the month
--
-- The month figure is weighted by that month's wet days, so both the dry
-- and the wet number use the same month weights.

WITH daily AS (
    SELECT
        CAST(started_at AS DATE) AS trip_date,
        count(*) AS rides,
        count(*) FILTER (WHERE rideable_type = 'electric_bike')
            AS electric_rides,
        count(*) FILTER (WHERE rideable_type = 'electric_bike'
                             AND member_casual = 'member')
            AS electric_member,
        count(*) FILTER (WHERE member_casual = 'member') AS member_rides,
        count(*) FILTER (WHERE rideable_type = 'electric_bike'
                             AND member_casual = 'casual')
            AS electric_casual,
        count(*) FILTER (WHERE member_casual = 'casual') AS casual_rides
    FROM trips
    GROUP BY 1
),

labelled AS (
    SELECT
        d.*,
        CASE
            WHEN w.precipitation_sum >= 1.0 THEN 1
            ELSE 0
        END AS wet,
        strftime(d.trip_date, '%Y-%m') AS month
    FROM daily AS d
    INNER JOIN weather AS w
        ON w.date = d.trip_date
),

monthly AS (
    SELECT
        month,
        wet,
        count(*) AS n_days,
        avg(100.0 * electric_rides / rides) AS e_share
    FROM labelled
    GROUP BY 1, 2
),

paired AS (
    SELECT
        month,
        max(n_days) FILTER (WHERE wet = 1) AS wet_days,
        max(e_share) FILTER (WHERE wet = 0) AS e_share_dry,
        max(e_share) FILTER (WHERE wet = 1) AS e_share_wet
    FROM monthly
    GROUP BY 1
),

month_matched AS (
    SELECT
        sum(e_share_dry * wet_days) / sum(wet_days) AS e_share_dry,
        sum(e_share_wet * wet_days) / sum(wet_days) AS e_share_wet
    FROM paired
),

station_rows AS (
    SELECT 'all trips' AS measure, 1 AS row_order,
        100.0 * sum(electric_rides) / sum(rides) AS e_bike_share_pct
    FROM labelled
    UNION ALL
    SELECT 'member trips', 2,
        100.0 * sum(electric_member) / sum(member_rides)
    FROM labelled
    UNION ALL
    SELECT 'casual trips', 3,
        100.0 * sum(electric_casual) / sum(casual_rides)
    FROM labelled
    UNION ALL
    SELECT 'dry days, month matched', 4, e_share_dry
    FROM month_matched
    UNION ALL
    SELECT 'wet days, month matched', 5, e_share_wet
    FROM month_matched
)

SELECT
    measure,
    ROUND(e_bike_share_pct, 1) AS e_bike_share_pct
FROM station_rows
ORDER BY row_order;
