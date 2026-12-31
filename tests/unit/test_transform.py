import pandas as pd
import pytest

from src.transform import transform_w


@pytest.fixture
def raw_data():
    return [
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

def test_transform_success(raw_data):
    df = transform_w(raw_data)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2

    assert list(df.columns) == [
        "city",
        "weather_date",
        "temperature_2m_max",
        "temperature_2m_min",
        "precipitation_sum",
        "wind_speed_10m_max",
        "weather_code"
    ]

    assert df["city"].tolist() == ["Athens", "Thessaloniki"]
    assert pd.api.types.is_datetime64_any_dtype(df["weather_date"])
    assert pd.api.types.is_float_dtype(df["temperature_2m_max"])
    assert pd.api.types.is_integer_dtype(df["weather_code"])


def test_transform_empty_data():
    with pytest.raises(
        ValueError,
        match="No data received for transformation"
    ):
        transform_w([])


def test_transform_error():
    invalid_data = [
        {
            "city": "Athens",
            "payload": {}
        }
    ]

    with pytest.raises(KeyError):
        transform_w(invalid_data)