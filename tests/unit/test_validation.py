import pandas as pd
import pytest

from src.transform import transform_w, validation_w


@pytest.fixture
def valid_df():
    raw_data = [
        {
            "city": "Athens",
            "payload": {
                "daily": {
                    "time": ["2026-12-30"],
                    "temperature_2m_max": [16],
                    "temperature_2m_min": [11.1],
                    "precipitation_sum": [2.5],
                    "wind_speed_10m_max": [5.8],
                    "weather_code": [3]
                }
            }
        },
        {
            "city": "Thessaloniki",
            "payload": {
                "daily": {
                    "time": ["2026-12-30"],
                    "temperature_2m_max": [14],
                    "temperature_2m_min": [9],
                    "precipitation_sum": [1.2],
                    "wind_speed_10m_max": [6.1],
                    "weather_code": [2]
                }
            }
        }
    ]

    return transform_w(raw_data)


def test_validation_success(valid_df):
    result = validation_w(valid_df)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert result.equals(valid_df)


def test_validation_error_structure(valid_df):
    invalid_df = valid_df.drop(columns=["city"])

    with pytest.raises(ValueError, match="Unexpected DataFrame structure"):
        validation_w(invalid_df)


def test_validation_error_temperature(valid_df):
    invalid_df = valid_df.copy()
    invalid_df.loc[0, "temperature_2m_max"] = 5.0

    with pytest.raises(
        ValueError,
        match="Maximum temperature cannot be lower than minimum temperature"
    ):
        validation_w(invalid_df)


def test_validation_error_weather_date(valid_df):
    invalid_df = valid_df.copy()
    invalid_df["weather_date"] = invalid_df["weather_date"].astype(str)

    with pytest.raises(ValueError, match="Invalid weather_date data type"):
        validation_w(invalid_df)


def test_validation_error_weather_code_type(valid_df):
    invalid_df = valid_df.copy()
    invalid_df["weather_code"] = invalid_df["weather_code"].astype(float)

    with pytest.raises(ValueError, match="Invalid weather_code data type"):
        validation_w(invalid_df)


def test_validation_error_invalid_weather_code(valid_df):
    invalid_df = valid_df.copy()
    invalid_df.loc[0, "weather_code"] = 999

    with pytest.raises(ValueError, match="Invalid weather codes found"):
        validation_w(invalid_df)


def test_validation_error_missing_values(valid_df):
    invalid_df = valid_df.copy()
    invalid_df.loc[0, "city"] = None

    with pytest.raises(ValueError, match="Missing values found in city"):
        validation_w(invalid_df)


def test_validation_error_duplicates(valid_df):
    invalid_df = pd.concat(
        [valid_df, valid_df.iloc[[0]]],
        ignore_index=True
    )

    with pytest.raises(
        ValueError,
        match="Duplicate records found in Silver DataFrame"
    ):
        validation_w(invalid_df)


def test_validation_error_negative_wind(valid_df):
    invalid_df = valid_df.copy()
    invalid_df.loc[0, "wind_speed_10m_max"] = -5.0

    with pytest.raises(ValueError, match="Wind speed cannot be negative"):
        validation_w(invalid_df)


def test_validation_error_negative_precipitation(valid_df):
    invalid_df = valid_df.copy()
    invalid_df.loc[0, "precipitation_sum"] = -2.0

    with pytest.raises(ValueError, match="Precipitation cannot be negative"):
        validation_w(invalid_df)

def test_validation_error_float_type(valid_df):
    invalid_df = valid_df.copy()
    invalid_df["temperature_2m_max"] = invalid_df["temperature_2m_max"].astype("int64")

    with pytest.raises(
        TypeError,
        match="Invalid data type in column: temperature_2m_max"
    ):
        validation_w(invalid_df)


def test_validation_error_missing_weather_date(valid_df):
    invalid_df = valid_df.copy()
    invalid_df.loc[0, "weather_date"] = pd.NaT

    with pytest.raises(
        ValueError,
        match="Missing values found in weather_date"
    ):
        validation_w(invalid_df)