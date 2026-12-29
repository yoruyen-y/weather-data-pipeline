-- 1) Daily weather summary for each city.
-- Convert the timestamp to Istanbul local time before grouping by calendar day.
SELECT
    city,
    (weather_time AT TIME ZONE 'Europe/Istanbul')::date AS weather_date,
    COUNT(*) AS hours_observed,
    ROUND(AVG(temperature_2m)::numeric, 1) AS avg_temperature_c,
    ROUND(MIN(temperature_2m)::numeric, 1) AS min_temperature_c,
    ROUND(MAX(temperature_2m)::numeric, 1) AS max_temperature_c,
    ROUND(SUM(precipitation)::numeric, 1) AS total_precipitation_mm,
    ROUND(MAX(wind_speed_10m)::numeric, 1) AS max_wind_speed_kmh
FROM weather_hourly
GROUP BY city, (weather_time AT TIME ZONE 'Europe/Istanbul')::date
ORDER BY city, weather_date DESC;

-- 2) Five hours with the most precipitation.
SELECT
    city,
    weather_time,
    precipitation AS precipitation_mm
FROM weather_hourly
WHERE precipitation IS NOT NULL
  AND precipitation > 0
ORDER BY precipitation DESC, weather_time
LIMIT 5;

-- 3) Five hours with the strongest wind.
SELECT
    city,
    weather_time,
    wind_speed_10m AS wind_speed_kmh
FROM weather_hourly
WHERE wind_speed_10m IS NOT NULL
ORDER BY wind_speed_10m DESC, weather_time
LIMIT 5;

-- 4) Average temperature by hour of day in Istanbul local time.
SELECT
    city,
    EXTRACT(HOUR FROM (weather_time AT TIME ZONE 'Europe/Istanbul'))::integer AS local_hour,
    COUNT(*) AS observations,
    ROUND(AVG(temperature_2m)::numeric, 1) AS avg_temperature_c
FROM weather_hourly
WHERE temperature_2m IS NOT NULL
GROUP BY
    city,
    EXTRACT(HOUR FROM (weather_time AT TIME ZONE 'Europe/Istanbul'))::integer
ORDER BY city, local_hour;
