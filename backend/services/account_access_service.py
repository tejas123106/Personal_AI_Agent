
from backend.services.user_service import get_user


def is_account_access_allowed(
    telegram_user_id: int
) -> bool:

    user = get_user(telegram_user_id)

    # New users can register.
    if user is None:
        return True

    # Existing inactive users cannot access services.
    return bool(user["is_active"])


def require_active_account(
    telegram_user_id: int
):

    if not is_account_access_allowed(
        telegram_user_id
    ):

        raise PermissionError(
            "Your account is inactive. "
            "Please complete your account deletion."
        )
