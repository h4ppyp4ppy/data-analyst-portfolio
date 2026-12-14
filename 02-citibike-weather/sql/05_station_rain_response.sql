-- Which stations lose the most rides on a wet day, and which keep going?
--
-- Rides grow through the season, so a plain wet-day average would mix the
-- rain effect with that growth. This query compares a station's wet days
-- only with its own dry days in the same month:
--
--   expected wet rides = (dry rides in the month / dry days in the month)
--                        x wet days in the month
--
-- summed over the six months, then compared with the rides the station
-- really had on wet days.
--
--   pct_change = 0    the station did as well on wet days as on its own
--                     dry days in the same month
--   pct_change < 0    the station lost rides to the rain
--
-- lost_rides_per_wet_day turns that gap into rides per wet day, so the
-- list can be ranked by size as well as by share.
--
-- first_half_pct and second_half_pct repeat the same sum for April to June
-- and July to September. They show whether a station's result holds in
-- both halves of the season.
--
-- Only stations with rides on all 183 days and at least 20,000 rides are
-- kept, so a station that opened or closed during the season cannot
-- distort the comparison.

WITH station_day AS (
    SELECT
        start_station_id,
        start_station_name,
        CAST(started_at AS DATE) AS trip_date,
        count(*) AS rides,
        count(*) FILTER (WHERE member_casual = 'casual') AS casual_rides
    FROM trips
    WHERE start_station_id IS NOT NULL
    GROUP BY 1, 2, 3
),

calendar AS (
    SELECT
        d.trip_date,
        date_trunc('month', d.trip_date) AS month,
        CASE
            WHEN w.precipitation_sum >= 1.0 THEN 'wet'
            ELSE 'dry'
        END AS day_type
    FROM daily_rides AS d
    INNER JOIN weather AS w
        ON w.date = d.trip_date
),

month_calendar AS (
    SELECT
        month,
        count(*) FILTER (WHERE day_type = 'dry') AS dry_days,
        count(*) FILTER (WHERE day_type = 'wet') AS wet_days
    FROM calendar
    GROUP BY 1
),

station_month AS (
    SELECT
        s.start_station_id,
        c.month,
        sum(s.rides) FILTER (WHERE c.day_type = 'dry') AS dry_rides,
        sum(s.rides) FILTER (WHERE c.day_type = 'wet') AS wet_rides
    FROM station_day AS s
    INNER JOIN calendar AS c
        ON c.trip_date = s.trip_date
    GROUP BY 1, 2
),

station AS (
    SELECT
        sm.start_station_id,
        m.month,
        sm.dry_rides,
        sm.wet_rides,
        m.dry_days,
        m.wet_days,
        -- Rides the station would have had at its own dry-day rate
        -- for these wet days.
        sm.dry_rides / m.dry_days * m.wet_days AS expected_wet_rides
    FROM station_month AS sm
    INNER JOIN month_calendar AS m
        ON m.month = sm.month
),

totals AS (
    SELECT
        start_station_id,
        sum(dry_rides) + sum(wet_rides) AS total_rides,
        sum(dry_rides) AS dry_rides,
        sum(wet_rides) AS wet_rides,
        sum(expected_wet_rides) AS expected_wet_rides,
        sum(expected_wet_rides) FILTER (WHERE month < DATE '2025-07-01')
            AS expected_h1,
        sum(wet_rides) FILTER (WHERE month < DATE '2025-07-01')
            AS wet_h1,
        sum(expected_wet_rides) FILTER (WHERE month >= DATE '2025-07-01')
            AS expected_h2,
        sum(wet_rides) FILTER (WHERE month >= DATE '2025-07-01')
            AS wet_h2
    FROM station
    GROUP BY 1
),

names AS (
    SELECT
        start_station_id,
        max(start_station_name) AS station_name,
        count(*) AS days_present,
        sum(casual_rides) AS casual_rides
    FROM station_day
    GROUP BY 1
)

SELECT
    n.station_name,
    t.start_station_id,
    t.total_rides,
    n.days_present,
    ROUND(100.0 * n.casual_rides / t.total_rides, 1) AS casual_share_pct,
    t.dry_rides,
    t.wet_rides,
    ROUND(t.dry_rides / 115.0, 1) AS rides_per_dry_day,
    ROUND(100.0 * (t.wet_rides - t.expected_wet_rides)
        / t.expected_wet_rides, 1) AS pct_change,
    ROUND((t.expected_wet_rides - t.wet_rides) / 68.0, 1)
        AS lost_rides_per_wet_day,
    ROUND(100.0 * (t.wet_h1 - t.expected_h1) / t.expected_h1, 1)
        AS first_half_pct,
    ROUND(100.0 * (t.wet_h2 - t.expected_h2) / t.expected_h2, 1)
        AS second_half_pct
FROM totals AS t
INNER JOIN names AS n
    ON n.start_station_id = t.start_station_id
WHERE n.days_present = 183
    AND t.total_rides >= 20000
ORDER BY lost_rides_per_wet_day DESC, t.start_station_id;
