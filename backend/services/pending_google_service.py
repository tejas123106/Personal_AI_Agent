
import secrets
import hashlib

from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert

from backend.database.cloud_models import GoogleAccount

from datetime import datetime, timedelta, timezone

from sqlalchemy import select, delete

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    PendingGoogleConnection
)

from backend.services.encryption_service import (
    encrypt_tokens
)


CONFIRMATION_EXPIRY_MINUTES = 10


def hash_confirmation(code: str) -> str:

    return hashlib.sha256(
        code.encode("utf-8")
    ).hexdigest()


def save_pending_google_connection(
    telegram_user_id: int,
    google_email: str,
    google_subject: str,
    tokens: dict
):

    confirmation_code = secrets.token_hex(16)

    expires_at = datetime.now(
        timezone.utc
    ) + timedelta(
        minutes=CONFIRMATION_EXPIRY_MINUTES
    )

    with CloudSessionLocal.begin() as db:

        user = db.execute(
            select(User).where(
                User.telegram_user_id == telegram_user_id,
                User.is_active.is_(True)
            ).with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise ValueError("Active user not found.")

        db.execute(
            delete(PendingGoogleConnection).where(
                PendingGoogleConnection.user_id == user.id
            )
        )

        pending = PendingGoogleConnection(
            user_id=user.id,
            google_email=google_email,
            google_subject=google_subject,
            encrypted_tokens=encrypt_tokens(tokens),
            confirmation_hash=hash_confirmation(
                confirmation_code
            ),
            expires_at=expires_at
        )

        db.add(pending)

    return confirmation_code


def cleanup_expired_google_connections():

    with CloudSessionLocal.begin() as db:

        result = db.execute(
            delete(PendingGoogleConnection).where(
                PendingGoogleConnection.expires_at
                <= datetime.now(timezone.utc)
            )
        )

        return result.rowcount


def confirm_google_connection(
    telegram_user_id: int,
    confirmation_code: str
):

    if not confirmation_code or len(confirmation_code) != 32:
        raise ValueError("Invalid confirmation code.")

    with CloudSessionLocal.begin() as db:

        user = db.execute(
            select(User).where(
                User.telegram_user_id == telegram_user_id,
                User.is_active.is_(True)
            ).with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise ValueError("Active user not found.")

        pending = db.execute(
            select(PendingGoogleConnection).where(
                PendingGoogleConnection.user_id == user.id
            ).with_for_update()
        ).scalar_one_or_none()

        if pending is None:
            raise ValueError("No pending Google connection.")

        if pending.expires_at <= datetime.now(timezone.utc):
            raise ValueError("Confirmation has expired.")

        if not secrets.compare_digest(
            pending.confirmation_hash,
            hash_confirmation(confirmation_code)
        ):
            raise ValueError("Invalid confirmation code.")

        statement = insert(GoogleAccount).values(
            user_id=user.id,
            google_email=pending.google_email,
            google_subject=pending.google_subject,
            encrypted_tokens=pending.encrypted_tokens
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

        result = {
            "google_email": pending.google_email,
            "connected": True
        }

        db.delete(pending)

        return result
