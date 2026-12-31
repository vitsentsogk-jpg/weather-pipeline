import logging

import pandas as pd
from sqlalchemy import bindparam, text
from sqlalchemy.dialects.postgresql import JSONB

from .database import get_engine

logger = logging.getLogger(__name__)

def load_bronze(all_data):
    
    insert_query = text('''
    INSERT INTO bronze.weather_raw (city, weather_date, payload)
    VALUES (:city, :weather_date, :payload)
    ON CONFLICT (city, weather_date)
    DO UPDATE SET
        payload = EXCLUDED.payload,
        loaded_at = CURRENT_TIMESTAMP
    ''').bindparams(
        bindparam("payload", type_=JSONB)
    )
    
    logger.info("Insert_query created successfully")

    try:
        engine = get_engine()

        with engine.begin() as connection:
            logger.info("PostgreSQL connection successful!")

            for item in all_data:
                city = item["city"]
                weather_date = item["payload"]["daily"]["time"][0]
                payload = item["payload"]

                
                connection.execute(insert_query, {
                    "city": city,
                    "weather_date": weather_date,
                    "payload": payload
                    })
            
            logger.info("Bronze loading successful")
    
    except Exception as e:
        logger.error(f"Bronze loading failed: {e}")
        raise



def load_silver(df):

    insert_query_s = text('''INSERT INTO silver.weather_daily(
        city,
        weather_date,
        temperature_2m_max,
        temperature_2m_min,
        precipitation_sum,
        wind_speed_10m_max,
        weather_code)
    VALUES (:city, :weather_date, :temperature_2m_max,
             :temperature_2m_min, :precipitation_sum,
             :wind_speed_10m_max, :weather_code)
    ON CONFLICT (city, weather_date)
    DO UPDATE SET
        temperature_2m_max = EXCLUDED.temperature_2m_max,
        temperature_2m_min = EXCLUDED.temperature_2m_min,
        precipitation_sum = EXCLUDED.precipitation_sum,
        wind_speed_10m_max = EXCLUDED.wind_speed_10m_max,
        weather_code = EXCLUDED.weather_code
    ''')

    logger.info("Insert_query_s created successfully")

    try:
        engine = get_engine()

        with engine.begin() as connection:
            logger.info("PostgreSQL connection successful!")

            for _, row in df.iterrows():
                values = {
                    "city": row["city"],
                    "weather_date": row["weather_date"],
                    "temperature_2m_max": row["temperature_2m_max"],
                    "temperature_2m_min": row["temperature_2m_min"],
                    "precipitation_sum": row["precipitation_sum"],
                    "wind_speed_10m_max": row["wind_speed_10m_max"],
                    "weather_code": row["weather_code"]
                }

                values = {
                    key: None if pd.isna(value) else value
                    for key, value in values.items()
                }

                connection.execute(insert_query_s, values)

            logger.info("Silver loading successful")
    
    except Exception as e:
        logger.error(f"Silver loading failed: {e}")
        raise

def load_gold(df):

    insert_query_dim_city = text('''INSERT INTO gold.dim_city(city)
    VALUES (:city)
    ON CONFLICT (city) DO NOTHING''')

    insert_query_dim_date = text('''INSERT INTO gold.dim_date(weather_date)
    VALUES (:weather_date)
    ON CONFLICT (weather_date) DO NOTHING''')

    insert_query_fact = text('''INSERT INTO gold.fact_weather_daily(
        date_key,
        city_key,
        temperature_2m_max,
        temperature_2m_min,
        precipitation_sum,
        wind_speed_10m_max,
        weather_code
    )
    SELECT
        d.date_key,
        c.city_key,
        s.temperature_2m_max,
        s.temperature_2m_min,
        s.precipitation_sum,
        s.wind_speed_10m_max,
        s.weather_code
    FROM silver.weather_daily AS s
    INNER JOIN gold.dim_city AS c
        ON s.city = c.city
    INNER JOIN gold.dim_date AS d
        ON s.weather_date::date = d.weather_date
    ON CONFLICT (city_key, date_key)
    DO UPDATE SET
        temperature_2m_max = EXCLUDED.temperature_2m_max,
        temperature_2m_min = EXCLUDED.temperature_2m_min,
        precipitation_sum = EXCLUDED.precipitation_sum,
        wind_speed_10m_max = EXCLUDED.wind_speed_10m_max,
        weather_code = EXCLUDED.weather_code
    ''')

    logger.info("Insert queries created successfully")

    try:
        engine = get_engine()

        with engine.begin() as connection:
            logger.info("PostgreSQL connection successful!")

            for city in df["city"].unique():
                connection.execute(insert_query_dim_city, {
                    "city": city})

            for weather_date in df["weather_date"].unique():
                connection.execute(insert_query_dim_date, {
                    "weather_date": weather_date})

            connection.execute(insert_query_fact)

        logger.info("Gold loading successful")
    
    except Exception as e:
        logger.error(f"Gold loading failed: {e}")
        raise