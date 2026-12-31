from unittest.mock import Mock, patch

import pytest
import requests

from src.extract import extract_w


# FIXTURE: Creates a new mock_response for each test.
# This keeps tests independent and prevents shared state between tests.
@pytest.fixture
def mock_response():
    mock_response = Mock()

    # Defines what the response.json() method will return.
    # return_value represents the fake API response.
    mock_response.json.return_value = {
        "daily": {
            "time": ["2026-12-30"],
            "temperature_2m_max": [16],
            "temperature_2m_min": [11.1],
            "precipitation_sum": [2.5],
            "wind_speed_10m_max": [5.8],
            "weather_code": [3]
        }
    }

    # Returns the Mock object so the test can use it.
    return mock_response


# TEST 1: Checks whether data extraction works correctly.
def test_extract_success(mock_response):

    # PATCH: Temporarily replaces requests.get with a Mock.
    # No real API request is performed.
    with patch("src.extract.requests.get") as mock_get:

        # Makes mock_get return the mock_response object.
        mock_get.return_value = mock_response

        # Calls the actual extract_w() function.
        result = extract_w("2026-12-30")

        # Checks that data for all 6 cities is returned.
        assert len(result) == 6, "Expected 6 cities"

        # Checks that every record contains city and payload.
        assert all("city" in item and "payload" in item for item in result)

        # Checks that requests.get() was called 6 times.
        assert mock_get.call_count == 6


# TEST 2: Checks how the function handles an HTTP error.
def test_extract_http_error(mock_response):

    with patch("src.extract.requests.get") as mock_get:

        mock_get.return_value = mock_response

        # SIDE_EFFECT: Raises HTTPError when raise_for_status() is called.
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError

        # RAISES: Checks that extract_w() raises the expected exception.
        with pytest.raises(requests.exceptions.HTTPError):
            extract_w("2026-12-30")


# TEST 3: Checks how the function handles a request timeout.
def test_extract_timeout(mock_response):

    with patch("src.extract.requests.get") as mock_get:

        # Makes the request itself raise a Timeout exception.
        mock_get.side_effect = requests.exceptions.Timeout

        # Checks that extract_w() raises the expected Timeout exception.
        with pytest.raises(requests.exceptions.Timeout):
            extract_w("2026-12-30")


# TEST 4: Checks how the function handles an invalid JSON response.
def test_extract_invalid_json(mock_response):

    with patch("src.extract.requests.get") as mock_get:

        mock_get.return_value = mock_response

        # The request succeeds, but response.json() raises an exception.
        # Simulates an invalid JSON API response.
        mock_response.json.side_effect = requests.exceptions.JSONDecodeError(
            "Invalid JSON", "not-json", 0
        )

        # Checks that the expected JSONDecodeError is raised.
        with pytest.raises(requests.exceptions.JSONDecodeError):
            extract_w("2026-12-30")