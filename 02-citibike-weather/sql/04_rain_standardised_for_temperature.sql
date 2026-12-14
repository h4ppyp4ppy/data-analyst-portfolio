-- One line per day kind: the wet-day drop with no control, next to the
-- same drop after matching wet and dry days on temperature band.
--
-- Method: for each day kind and temperature band, take the percentage
-- change from dry days to wet days. Then average those changes, with
-- each band weighted by how many dry days it has. The result answers:
-- how much would rain cut rides if wet and dry days had the same
-- temperature mix?
--
-- The gap between the two columns is not a formal decomposition. It
-- shows how much of the raw gap goes away once temperature is held
-- fixed.

WITH daily AS (
    SELECT
        d.trip_date,
        d.member_rides,
        d.casual_rides,
        d.member_rides + d.casual_rides AS total_rides,
        w.temperature_2m_mean,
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

-- Copy every day once more under the label 'all days', so the same
-- queries give both the split result and the whole-period result.
pooled AS (
    SELECT * FROM daily
    UNION ALL
    SELECT
        trip_date,
        member_rides,
        casual_rides,
        total_rides,
        temperature_2m_mean,
        day_type,
        'all days' AS day_kind,
        band_order
    FROM daily
),

simple AS (
    SELECT
        day_kind,
        100.0 * (
            avg(member_rides) FILTER (WHERE day_type = 'wet')
            - avg(member_rides) FILTER (WHERE day_type = 'dry')
        ) / avg(member_rides) FILTER (WHERE day_type = 'dry')
            AS member_pct,
        100.0 * (
            avg(casual_rides) FILTER (WHERE day_type = 'wet')
            - avg(casual_rides) FILTER (WHERE day_type = 'dry')
        ) / avg(casual_rides) FILTER (WHERE day_type = 'dry')
            AS casual_pct,
        100.0 * (
            avg(total_rides) FILTER (WHERE day_type = 'wet')
            - avg(total_rides) FILTER (WHERE day_type = 'dry')
        ) / avg(total_rides) FILTER (WHERE day_type = 'dry')
            AS total_pct
    FROM pooled
    GROUP BY 1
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
    FROM pooled
    GROUP BY 1, 2
),

band_pct AS (
    SELECT
        day_kind,
        band_order,
        dry_days,
        wet_days,
        100.0 * (member_wet - member_dry) / member_dry AS member_pct,
        100.0 * (casual_wet - casual_dry) / casual_dry AS casual_pct,
        100.0 * (total_wet - total_dry) / total_dry AS total_pct
    FROM cells
)

SELECT
    s.day_kind,
    ROUND(s.member_pct, 1) AS member_pct_simple,
    ROUND(
        sum(b.member_pct * b.dry_days) / sum(b.dry_days), 1
    ) AS member_pct_same_temp,
    ROUND(s.casual_pct, 1) AS casual_pct_simple,
    ROUND(
        sum(b.casual_pct * b.dry_days) / sum(b.dry_days), 1
    ) AS casual_pct_same_temp,
    ROUND(s.total_pct, 1) AS total_pct_simple,
    ROUND(
        sum(b.total_pct * b.dry_days) / sum(b.dry_days), 1
    ) AS total_pct_same_temp,
    min(b.wet_days) AS fewest_wet_days_in_a_band
FROM simple AS s
INNER JOIN band_pct AS b
    ON b.day_kind = s.day_kind
GROUP BY s.day_kind, s.member_pct, s.casual_pct, s.total_pct
ORDER BY s.day_kind;
