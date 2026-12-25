-- Connect to the weather database.
\c weather
-- =========================================================
-- BRONZE LAYER
-- Stores the original raw data received from the API.
-- =========================================================

-- Create the Bronze schema if it does not already exist.
-- A schema helps organize tables into logical data layers.
CREATE SCHEMA IF NOT EXISTS bronze;

-- Create the raw weather table.
CREATE TABLE IF NOT EXISTS bronze.weather_raw (

    -- Unique identifier for each raw record.
    id SERIAL PRIMARY KEY,

    -- Name of the city from which the weather data was collected.
    -- NOT NULL ensures that every record has a city.
    city VARCHAR NOT NULL,

    -- Date to which the weather measurements belong.
    -- NOT NULL ensures that every record has a weather date.
    weather_date DATE NOT NULL,

    -- Stores the complete original JSON response from the API.
    -- JSONB allows PostgreSQL to store and query JSON data efficiently.
    -- NOT NULL ensures that every record contains the original API response.
    payload JSONB NOT NULL,

    -- Records when the raw data was inserted into the database.
    -- CURRENT_TIMESTAMP is automatically used if no value is provided.
    loaded_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    -- Prevents duplicate raw records for the same city and date.
    -- This supports idempotent data ingestion.
    UNIQUE (city, weather_date)
);


-- =========================================================
-- SILVER LAYER
-- Stores cleaned and structured daily weather data.
-- =========================================================

-- Create the Silver schema if it does not already exist.
CREATE SCHEMA IF NOT EXISTS silver;

-- Create the cleaned daily weather table.
CREATE TABLE IF NOT EXISTS silver.weather_daily (

    -- Unique identifier for each cleaned record.
    id SERIAL PRIMARY KEY,

    -- City associated with the weather measurements.
    city VARCHAR(50) NOT NULL,

    -- Date of the weather measurements.
    weather_date DATE NOT NULL,

    -- Maximum temperature recorded during the day.
    temperature_2m_max FLOAT,

    -- Minimum temperature recorded during the day.
    temperature_2m_min FLOAT,

    -- Total precipitation during the day, measured in millimeters.
    precipitation_sum FLOAT,

    -- Maximum wind speed recorded during the day.
    wind_speed_10m_max FLOAT,

    -- Weather condition code provided by the Open-Meteo API.
    weather_code INT,

    -- Records when the cleaned data was inserted into the database.
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    -- Ensures that each city has only one daily weather record.
    -- Prevents duplicate records during repeated ETL executions.
    UNIQUE (city, weather_date)
);


-- =========================================================
-- GOLD LAYER
-- Stores analytics-ready data using a Star Schema.
-- =========================================================

-- Create the Gold schema if it does not already exist.
CREATE SCHEMA IF NOT EXISTS gold;


-- ---------------------------------------------------------
-- DATE DIMENSION
-- Stores calendar information used by the fact table.
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS gold.dim_date (

    -- Surrogate primary key generated automatically.
    date_key BIGINT NOT NULL GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Actual calendar date.
    -- UNIQUE ensures that each date exists only once.
    weather_date DATE UNIQUE NOT NULL
);


-- ---------------------------------------------------------
-- CITY DIMENSION
-- Stores information about the cities included in the project.
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS gold.dim_city (

    -- Surrogate primary key generated automatically.
    city_key BIGINT NOT NULL GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- City name.
    -- UNIQUE ensures that each city is stored only once.
    city VARCHAR(50) UNIQUE NOT NULL
);


-- ---------------------------------------------------------
-- WEATHER FACT TABLE
-- Stores daily weather measurements linked to the dimensions.
-- Grain: One record per city per weather date.
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS gold.fact_weather_daily (

    -- Surrogate primary key for each fact record.
    fact_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Foreign key referencing the date dimension.
    date_key BIGINT NOT NULL REFERENCES gold.dim_date(date_key),

    -- Foreign key referencing the city dimension.
    city_key BIGINT NOT NULL REFERENCES gold.dim_city(city_key),

    -- Maximum temperature recorded during the day.
    temperature_2m_max FLOAT,

    -- Minimum temperature recorded during the day.
    temperature_2m_min FLOAT,

    -- Total daily precipitation in millimeters.
    precipitation_sum FLOAT,

    -- Maximum daily wind speed.
    wind_speed_10m_max FLOAT,

    -- Weather condition code.
    weather_code INT,

    -- Records when the fact record was inserted.
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    -- Ensures one fact record per city and date.
    -- Prevents duplicate measurements in the Star Schema.
    UNIQUE (city_key, date_key)
);

