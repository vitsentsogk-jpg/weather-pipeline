import logging

import pandas as pd

float_columns = [
   "temperature_2m_max",
   "temperature_2m_min",
   "precipitation_sum",
   "wind_speed_10m_max"
]

logger = logging.getLogger(__name__)

def transform_w(all_data):

    logger.info("Starting data transformation...")

    try:
        if not all_data:
            raise ValueError("No data received for transformation")
            
        df = pd.DataFrame(all_data)

        city_data = []

        for i in range(len(all_data)):
            df_cut = df["payload"][i]["daily"]
            
            city_record = {
                "city": df["city"][i],
                "weather_date": df_cut["time"][0],
                "temperature_2m_max": df_cut["temperature_2m_max"][0],
                "temperature_2m_min": df_cut["temperature_2m_min"][0],
                "precipitation_sum": df_cut["precipitation_sum"][0],
                "wind_speed_10m_max": df_cut["wind_speed_10m_max"][0],
                "weather_code": df_cut["weather_code"][0]
            }
            city_data.append(city_record)

        df_silver=pd.DataFrame(city_data)

        df_silver[float_columns] = df_silver[float_columns].astype("float64")

        df_silver["weather_date"] = pd.to_datetime(df_silver["weather_date"])

        df_silver["weather_code"] = df_silver["weather_code"].astype("Int64")

        logger.info("Data transformation completed successfully. Silver DataFrame created.")
        
        return df_silver
    
    except Exception as e:
        logger.error(f"Transformation failed: {e}")
        raise

def validation_w(df):

    logger.info("Starting data Validation...")

    expected_columns = [
    "city",
    "weather_date",
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "wind_speed_10m_max",
    "weather_code"
]

    if list(df.columns) != expected_columns:
        raise ValueError("Unexpected DataFrame structure")

    logger.info("DataFrame structure validation successful")

    if not pd.api.types.is_datetime64_any_dtype(df["weather_date"]):
        raise ValueError("Invalid weather_date data type")

    if not pd.api.types.is_integer_dtype(df["weather_code"]):
        raise ValueError("Invalid weather_code data type")

    valid_weather_codes = {
    0, 1, 2, 3,
    45, 48,
    51, 53, 55, 56, 57,
    61, 63, 65, 66, 67,
    71, 73, 75, 77,
    80, 81, 82,
    85, 86,
    95, 96, 99
}

    invalid_codes = df.loc[
        df["weather_code"].notna() &
        ~df["weather_code"].isin(valid_weather_codes),
        "weather_code"
]

    if not invalid_codes.empty:
        raise ValueError(
            f"Invalid weather codes found: {invalid_codes.unique().tolist()}"
        )

    logger.info("Weather code validation successful")

    for column in float_columns:
        if not pd.api.types.is_float_dtype(df[column]):
            raise TypeError(f"Invalid data type in column: {column}")

    logger.info("Float data type validation successful")

    if df["city"].isna().any():
        raise ValueError("Missing values found in city")

    if df["weather_date"].isna().any():
        raise ValueError("Missing values found in weather_date")

    logger.info("Missing values validation successful")

    #--------

    if (df["temperature_2m_max"] < df["temperature_2m_min"]).any():
        raise ValueError("Maximum temperature cannot be lower than minimum temperature")

    logger.info("Temperature validation successful")

    #------

    if df.duplicated(subset=["city", "weather_date"]).any():
        raise ValueError("Duplicate records found in Silver DataFrame")
    
    logger.info("Duplicate validation successful")

    #---

    if (df["wind_speed_10m_max"] < 0).any():
        raise ValueError("Wind speed cannot be negative")

    logger.info("Wind speed validation successful")

    if (df["precipitation_sum"] < 0).any():
         raise ValueError("Precipitation cannot be negative")

    logger.info("Precipitation validation successful")

    logger.info("Data validation completed successfully.")

    return df