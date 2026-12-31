from unittest.mock import patch

import pytest

from src.database import get_engine


def test_get_engine_success():
    with (
        patch.dict(
            "os.environ",
            {
                "DB_USER": "test_user",
                "DB_PASSWORD": "test_password",
                "DB_HOST": "localhost",
                "DB_PORT": "5432",
                "DB_NAME": "test_db",
            },
        ),
        patch("src.database.create_engine") as mock_create_engine,
    ):
        mock_engine = mock_create_engine.return_value

        engine = get_engine()

        mock_create_engine.assert_called_once()
        assert engine == mock_engine


def test_get_engine_error():
    with (
        patch.dict(
            "os.environ",
            {
                "DB_USER": "test_user",
                "DB_PASSWORD": "test_password",
                "DB_HOST": "localhost",
                "DB_PORT": "5432",
                "DB_NAME": "test_db",
            },
        ),
        patch("src.database.create_engine") as mock_create_engine,
    ):
        mock_create_engine.side_effect = Exception("Engine creation failed")

        with pytest.raises(Exception, match="Engine creation failed"):
            get_engine()


def test_get_engine_missing_env():
    with (
        patch.dict(
            "os.environ",
            {
                "DB_USER": "test_user",
                "DB_PASSWORD": "test_password",
                "DB_HOST": "localhost",
                "DB_PORT": "",
                "DB_NAME": "test_db",
            },
        ),
        pytest.raises(ValueError),
    ):
        get_engine()
