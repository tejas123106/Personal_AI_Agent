
import pytest

from unittest.mock import patch

from backend.services.account_access_service import (
    is_account_access_allowed,
    require_active_account
)


SERVICE_PATH = (
    "backend.services.account_access_service.get_user"
)


def test_new_user_access():

    with patch(
        SERVICE_PATH,
        return_value=None
    ):

        assert is_account_access_allowed(1001)


def test_active_user_access():

    with patch(
        SERVICE_PATH,
        return_value={"is_active": True}
    ):

        assert is_account_access_allowed(1001)


def test_inactive_user_access():

    with patch(
        SERVICE_PATH,
        return_value={"is_active": False}
    ):

        assert not is_account_access_allowed(1001)


def test_inactive_user_permission_error():

    with patch(
        SERVICE_PATH,
        return_value={"is_active": False}
    ):

        with pytest.raises(PermissionError):

            require_active_account(1001)


def test_database_failure():

    with patch(
        SERVICE_PATH,
        side_effect=RuntimeError("Database unavailable")
    ):

        with pytest.raises(RuntimeError):

            is_account_access_allowed(1001)
