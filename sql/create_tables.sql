-- One row per city and weather hour.
-- Temperature is in Celsius, precipitation in millimeters, and wind in km/h.
CREATE TABLE IF NOT EXISTS weather_hourly (
    weather_time TIMESTAMPTZ NOT NULL,
    city TEXT NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    temperature_2m DOUBLE PRECISION,
    precipitation DOUBLE PRECISION,
    wind_speed_10m DOUBLE PRECISION,
    PRIMARY KEY (city, weather_time)
);
