
from sqlalchemy import select, delete, func
from sqlalchemy.dialects.postgresql import insert

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    GoogleAccount
)

from backend.services.encryption_service import (
    encrypt_tokens,
    decrypt_tokens
)


def save_google_account(
    telegram_user_id: int,
    google_email: str,
    google_subject: str,
    tokens: dict
):

    if not google_email or not google_subject:
        raise ValueError("Invalid Google account.")

    if not tokens.get("refresh_token"):
        raise ValueError("Refresh token is required.")

    encrypted = encrypt_tokens(tokens)

    with CloudSessionLocal.begin() as db:

        user = db.execute(
            select(User).where(
                User.telegram_user_id == telegram_user_id,
                User.is_active.is_(True)
            ).with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise ValueError("Active user not found.")

        statement = insert(GoogleAccount).values(
            user_id=user.id,
            google_email=google_email,
            google_subject=google_subject,
            encrypted_tokens=encrypted
        )

        statement = statement.on_conflict_do_update(
            index_elements=["user_id"],
            set_={
                "google_email": statement.excluded.google_email,
                "google_subject": statement.excluded.google_subject,
                "encrypted_tokens": statement.excluded.encrypted_tokens,
                "updated_at": func.now()
            }
        )

        db.execute(statement)

        return {
            "telegram_user_id": telegram_user_id,
            "google_email": google_email,
            "connected": True
        }


def get_google_account(telegram_user_id: int):

    with CloudSessionLocal() as db:

        account = db.execute(
            select(GoogleAccount)
            .join(User, GoogleAccount.user_id == User.id)
            .where(
                User.telegram_user_id == telegram_user_id,
                User.is_active.is_(True)
            )
        ).scalar_one_or_none()

        if account is None:
            return None

        return {
            "google_email": account.google_email,
            "google_subject": account.google_subject,
            "connected": True
        }


def get_google_tokens(telegram_user_id: int):

    with CloudSessionLocal() as db:

        account = db.execute(
            select(GoogleAccount)
            .join(User, GoogleAccount.user_id == User.id)
            .where(
                User.telegram_user_id == telegram_user_id,
                User.is_active.is_(True)
            )
        ).scalar_one_or_none()

        if account is None:
            return None

        return decrypt_tokens(
            account.encrypted_tokens
        )


def is_google_connected(telegram_user_id: int):

    return get_google_account(
        telegram_user_id
    ) is not None


def remove_google_account(telegram_user_id: int):

    with CloudSessionLocal.begin() as db:

        user = db.execute(
            select(User).where(
                User.telegram_user_id == telegram_user_id
            ).with_for_update()
        ).scalar_one_or_none()

        if user is None:
            return False

        result = db.execute(
            delete(GoogleAccount).where(
                GoogleAccount.user_id == user.id
            )
        )

        return result.rowcount > 0
