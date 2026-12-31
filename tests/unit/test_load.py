from unittest.mock import Mock, patch

import pandas as pd
import pytest

from src.load import load_bronze, load_gold, load_silver


@pytest.fixture
def mock_engine():
    mock_engine = Mock()
    mock_connection = Mock()

    mock_engine.begin.return_value = Mock()
    mock_engine.begin.return_value.__enter__ = Mock(return_value=mock_connection)
    mock_engine.begin.return_value.__exit__ = Mock(return_value=False)

    return mock_engine, mock_connection

@pytest.fixture
def silver_df():
    return pd.DataFrame([
    {
        "city": "Athens",
        "weather_date": "2026-12-30",
        "temperature_2m_max": 16.0,
        "temperature_2m_min": 11.1,
        "precipitation_sum": 2.5,
        "wind_speed_10m_max": 5.8,
        "weather_code": 3
    },
    {
        "city": "Thessaloniki",
        "weather_date": "2026-12-30",
        "temperature_2m_max": 14.0,
        "temperature_2m_min": 9.0,
        "precipitation_sum": 1.2,
        "wind_speed_10m_max": 6.1,
        "weather_code": 2
    },
    {
        "city": "Patras",
        "weather_date": "2026-12-30",
        "temperature_2m_max": 17.0,
        "temperature_2m_min": 12.0,
        "precipitation_sum": 0.5,
        "wind_speed_10m_max": 4.5,
        "weather_code": 1
    },
    {
        "city": "Heraklion",
        "weather_date": "2026-12-30",
        "temperature_2m_max": 19.0,
        "temperature_2m_min": 14.0,
        "precipitation_sum": 0.0,
        "wind_speed_10m_max": 5.0,
        "weather_code": 0
    },
    {
        "city": "Larissa",
        "weather_date": "2026-12-30",
        "temperature_2m_max": 13.0,
        "temperature_2m_min": 7.0,
        "precipitation_sum": 3.0,
        "wind_speed_10m_max": 7.2,
        "weather_code": 61
    },
    {
        "city": "Kavala",
        "weather_date": "2026-12-30",
        "temperature_2m_max": 12.0,
        "temperature_2m_min": 8.0,
        "precipitation_sum": 2.0,
        "wind_speed_10m_max": 6.5,
        "weather_code": 3
    }
])  

def test_load_bronze_success(mock_engine):
    engine, connection = mock_engine
    all_data = [
        {
            "city": "Athens",
            "payload": {
                "daily": {
                    "time": ["2026-12-30"]
                }
            }
        }
    ]

    with patch("src.load.get_engine", return_value=engine) as mock_get_engine:
        load_bronze(all_data)
        engine.begin.assert_called_once()
        connection.execute.assert_called_once()
        mock_get_engine.assert_called_once()
        args, _ = connection.execute.call_args
        assert args[1]["city"] == "Athens"
        assert args[1]["weather_date"] == "2026-12-30"
        assert args[1]["payload"] == all_data[0]["payload"]

def test_load_bronze_error():
     with patch("src.load.get_engine") as mock_get_engine:
        mock_get_engine.side_effect = Exception("Database connection failed")


        with pytest.raises(Exception, match="Database connection failed"):
            load_bronze([])

def test_load_bronze_multiple_records(mock_engine):
    engine, connection = mock_engine

    all_data = [
    {
        "city": "Athens",
        "payload": {"daily": {"time": ["2026-12-30"]}}
    },
    {
        "city": "Thessaloniki",
        "payload": {"daily": {"time": ["2026-12-30"]}}
    },
    {
        "city": "Patras",
        "payload": {"daily": {"time": ["2026-12-30"]}}
    },
    {
        "city": "Heraklion",
        "payload": {"daily": {"time": ["2026-12-30"]}}
    },
    {
        "city": "Larissa",
        "payload": {"daily": {"time": ["2026-12-30"]}}
    },
    {
        "city": "Kavala",
        "payload": {"daily": {"time": ["2026-12-30"]}}    
    }
]

    with patch("src.load.get_engine", return_value=engine):
        load_bronze(all_data)
        assert connection.execute.call_count == 6

def test_load_silver_success(mock_engine):
    engine, connection = mock_engine

    df = pd.DataFrame([
    {
        "city": "Athens",
        "weather_date": "2026-12-30",
        "temperature_2m_max": 16.0,
        "temperature_2m_min": 11.1,
        "precipitation_sum": 2.5,
        "wind_speed_10m_max": 5.8,
        "weather_code": 3
    }
])

    with patch("src.load.get_engine", return_value=engine) as mock_get_engine:
        load_silver(df)
        engine.begin.assert_called_once()
        connection.execute.assert_called_once()
        mock_get_engine.assert_called_once()
        args, _ = connection.execute.call_args
        assert args[1]["city"] == "Athens"
        assert args[1]["weather_date"] == "2026-12-30"
        assert args[1]["temperature_2m_max"] == 16.0
        assert args[1]["temperature_2m_min"] == 11.1
        assert args[1]["precipitation_sum"] == 2.5
        assert args[1]["wind_speed_10m_max"] == 5.8
        assert args[1]["weather_code"] == 3

def test_load_silver_error():
     with patch("src.load.get_engine") as mock_get_engine:
        mock_get_engine.side_effect = Exception("Database connection failed")


        with pytest.raises(Exception, match="Database connection failed"):
            load_silver([])

def test_load_silver_multiple_records(mock_engine,silver_df):
    engine, connection = mock_engine

    with patch("src.load.get_engine", return_value=engine):
        load_silver(silver_df)
        assert connection.execute.call_count == 6

def test_load_gold_success(mock_engine,silver_df):
    engine, connection = mock_engine

    with patch("src.load.get_engine", return_value=engine) as mock_get_engine:
        load_gold(silver_df)

        assert connection.execute.call_count == 8
        engine.begin.assert_called_once()
        mock_get_engine.assert_called_once()

        calls = connection.execute.call_args_list
        assert len(calls) == 8

def test_gold_silver_error():
     with patch("src.load.get_engine") as mock_get_engine:
        mock_get_engine.side_effect = Exception("Database connection failed")


        with pytest.raises(Exception, match="Database connection failed"):
            load_gold([])

def test_load_gold_multiple_records(mock_engine,silver_df):
    engine, connection = mock_engine

    with patch("src.load.get_engine", return_value=engine):
        load_gold(silver_df)
        assert connection.execute.call_count == 8