
import secrets
import hashlib
import base64

from datetime import datetime, timedelta, timezone

from sqlalchemy import select, delete

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    OAuthSession,
    PendingGoogleConnection

)

from backend.services.encryption_service import (
    encrypt_text,
    decrypt_text
)


SESSION_EXPIRY_MINUTES = 10


def hash_state(state: str) -> str:

    return hashlib.sha256(
        state.encode("utf-8")
    ).hexdigest()


def generate_code_challenge(verifier: str) -> str:

    digest = hashlib.sha256(
        verifier.encode("ascii")
    ).digest()

    return base64.urlsafe_b64encode(
        digest
    ).decode("ascii").rstrip("=")


def create_oauth_session(telegram_user_id: int):

    state = secrets.token_urlsafe(32)

    code_verifier = secrets.token_urlsafe(64)

    code_challenge = generate_code_challenge(
        code_verifier
    )

    expires_at = datetime.now(
        timezone.utc
    ) + timedelta(
        minutes=SESSION_EXPIRY_MINUTES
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

        # Increment authorization generation
        user.google_auth_generation += 1

        generation = user.google_auth_generation

        # Remove previous OAuth sessions
        db.execute(
            delete(OAuthSession).where(
                OAuthSession.user_id == user.id
            )
        )

        # Invalidate previous pending connections
        db.execute(
            delete(PendingGoogleConnection).where(
                PendingGoogleConnection.user_id == user.id
            )
        )

        session = OAuthSession(
            user_id=user.id,
            google_auth_generation=generation,
            state_hash=hash_state(state),
            encrypted_verifier=encrypt_text(
                code_verifier
            ),
            expires_at=expires_at
        )

        db.add(session)

    return {
        "state": state,
        "code_challenge": code_challenge,
        "expires_at": expires_at
    }


def consume_oauth_session(state: str):

    if not state or len(state) > 256:
        return None

    state_hash = hash_state(state)

    with CloudSessionLocal.begin() as db:

        session = db.execute(
            delete(OAuthSession)
            .where(
                OAuthSession.state_hash == state_hash
            )
            .returning(
                OAuthSession.user_id,
                OAuthSession.encrypted_verifier,
                OAuthSession.expires_at,
                OAuthSession.google_auth_generation
            )
        ).one_or_none()

        if session is None:
            return None

        if session.expires_at <= datetime.now(
            timezone.utc
        ):
            return None

        user = db.get(
            User,
            session.user_id
        )

        if user is None or not user.is_active:
            return None

        # Reject outdated authorization sessions
        if (
            user.google_auth_generation
            != session.google_auth_generation
        ):
            return None

        # Reject legacy sessions
        if session.google_auth_generation <= 0:
            return None

        code_verifier = decrypt_text(
            session.encrypted_verifier
        )

        return {
            "telegram_user_id": user.telegram_user_id,
            "user_id": user.id,
            "code_verifier": code_verifier,
            "google_auth_generation": (
                session.google_auth_generation
            )
        }


def cleanup_expired_sessions():

    with CloudSessionLocal.begin() as db:

        result = db.execute(
            delete(OAuthSession).where(
                OAuthSession.expires_at
                <= datetime.now(timezone.utc)
            )
        )

        return result.rowcount


def cancel_oauth_sessions(telegram_user_id: int):

    with CloudSessionLocal.begin() as db:

        user = db.execute(
            select(User).where(
                User.telegram_user_id == telegram_user_id
            ).with_for_update()
        ).scalar_one_or_none()

        if user is None:
            return False

        # Invalidate previous and in-progress authorizations
        user.google_auth_generation += 1

        # Remove existing OAuth sessions
        db.execute(
            delete(OAuthSession).where(
                OAuthSession.user_id == user.id
            )
        )

        # Remove pending Google connections
        db.execute(
            delete(PendingGoogleConnection).where(
                PendingGoogleConnection.user_id == user.id
            )
        )

        return True