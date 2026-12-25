\c weather

-- =========================================================
-- MONTHLY WEATHER SUMMARY
-- One row per city and month.
-- =========================================================
CREATE OR REPLACE VIEW gold.weather_monthly_summary AS
SELECT
    c.city,
    EXTRACT(YEAR FROM d.weather_date)::INT  AS year,
    EXTRACT(MONTH FROM d.weather_date)::INT AS month,

    -- Average of the daily max and min temperatures (°C)
    AVG(f.temperature_2m_max) AS avg_max_temperature,
    AVG(f.temperature_2m_min) AS avg_min_temperature,

    -- Total precipitation (mm)
    SUM(f.precipitation_sum)  AS total_precipitation,

    -- Average of the daily max wind speeds (km/h)
    AVG(f.wind_speed_10m_max) AS avg_max_wind_speed,

    -- Days with any precipitation (rain or snow)
    COUNT(*) FILTER (WHERE f.precipitation_sum > 0) AS rainy_days,

    -- Days with data; helps spot gaps
    COUNT(*) AS days_recorded
FROM gold.fact_weather_daily AS f
INNER JOIN gold.dim_city AS c ON f.city_key = c.city_key
INNER JOIN gold.dim_date AS d ON f.date_key = d.date_key
GROUP BY
    c.city,
    EXTRACT(YEAR FROM d.weather_date),
    EXTRACT(MONTH FROM d.weather_date);


-- =========================================================
-- ROLLING 30-DAY WEATHER SUMMARY
-- One row per city, counted back from the latest date
-- that has data (not from today's date).
-- =========================================================
CREATE OR REPLACE VIEW gold.weather_rolling_30_days AS
WITH latest_date AS (
    -- Latest date present in the fact table
    SELECT MAX(d.weather_date) AS max_date
    FROM gold.fact_weather_daily AS f
    INNER JOIN gold.dim_date AS d ON f.date_key = d.date_key
)
SELECT
    c.city,
    AVG(f.temperature_2m_max) AS avg_max_temperature,
    AVG(f.temperature_2m_min) AS avg_min_temperature,
    SUM(f.precipitation_sum)  AS total_precipitation,
    AVG(f.wind_speed_10m_max) AS avg_max_wind_speed,
    COUNT(*) FILTER (WHERE f.precipitation_sum > 0) AS rainy_days,
    COUNT(*)                  AS days_recorded,
    MAX(d.weather_date)       AS latest_weather_date
FROM gold.fact_weather_daily AS f
INNER JOIN gold.dim_city AS c ON f.city_key = c.city_key
INNER JOIN gold.dim_date AS d ON f.date_key = d.date_key
CROSS JOIN latest_date AS ld

-- The latest date plus the 29 days before it
WHERE d.weather_date BETWEEN ld.max_date - 29 AND ld.max_date
GROUP BY c.city;