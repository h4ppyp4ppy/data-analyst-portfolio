-- One row per day: rides joined to that day's weather.
-- Wet means at least 1 mm of rain, the usual threshold for rain that
-- people notice.

SELECT
    d.trip_date,
    d.rides,
    d.member_rides,
    d.casual_rides,
    CAST(w.precipitation_sum AS DOUBLE) AS rain_mm,
    ROUND(w.temperature_2m_mean, 1) AS temp_c,
    strftime(d.trip_date, '%a') AS weekday,
    CASE
        WHEN w.precipitation_sum >= 1.0 THEN 'wet'
        ELSE 'dry'
    END AS day_type
FROM daily_rides AS d
INNER JOIN weather AS w
    ON w.date = d.trip_date
ORDER BY d.trip_date;
