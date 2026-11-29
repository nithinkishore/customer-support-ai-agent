
from unittest.mock import MagicMock, patch

from app.database.connection import get_db


def test_get_db_returns_session():
    mock_session = MagicMock()

    with patch(
        "app.database.connection.SessionLocal",
        return_value=mock_session
    ):
        db_generator = get_db()
        db = next(db_generator)

        assert db is mock_session

        db_generator.close()
        mock_session.close.assert_called_once()


def test_get_db_closes_session_after_exception():
    mock_session = MagicMock()

    with patch(
        "app.database.connection.SessionLocal",
        return_value=mock_session
    ):
        db_generator = get_db()
        next(db_generator)

        try:
            db_generator.throw(RuntimeError("Test exception"))
        except RuntimeError:
            pass

        mock_session.close.assert_called_once()
