
from sqlalchemy import select, delete

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    GoogleAccount,
    OAuthSession,
    PendingGoogleConnection
)

from backend.services.encryption_service import (
    decrypt_tokens
)

from backend.services.google_revocation_service import (
    revoke_google_token
)


def disconnect_google_account(telegram_user_id: int):

    encrypted_credentials = []

    with CloudSessionLocal.begin() as db:

        user = db.execute(
            select(User).where(
                User.telegram_user_id == telegram_user_id
            ).with_for_update()
        ).scalar_one_or_none()

        if user is None:
            raise ValueError("User not found.")

        # Invalidate all previous OAuth authorizations
        user.google_auth_generation += 1

        account = db.execute(
            select(GoogleAccount).where(
                GoogleAccount.user_id == user.id
            )
        ).scalar_one_or_none()

        pending = db.execute(
            select(PendingGoogleConnection).where(
                PendingGoogleConnection.user_id == user.id
            )
        ).scalar_one_or_none()

        if account:
            encrypted_credentials.append(
                account.encrypted_tokens
            )

        if pending:
            encrypted_credentials.append(
                pending.encrypted_tokens
            )

        db.execute(
            delete(GoogleAccount).where(
                GoogleAccount.user_id == user.id
            )
        )

        db.execute(
            delete(OAuthSession).where(
                OAuthSession.user_id == user.id
            )
        )

        db.execute(
            delete(PendingGoogleConnection).where(
                PendingGoogleConnection.user_id == user.id
            )
        )

    revocation_results = []
    processed_tokens = set()

    for encrypted in encrypted_credentials:

        try:

            tokens = decrypt_tokens(encrypted)

            token = (
                tokens.get("refresh_token")
                or tokens.get("access_token")
            )

            if not token:
                revocation_results.append(False)
                continue

            if token in processed_tokens:
                continue

            processed_tokens.add(token)

            revocation_results.append(
                revoke_google_token(token)
            )

        except Exception:

            revocation_results.append(False)

    return {
        "disconnected": True,
        "had_credentials": bool(encrypted_credentials),
        "revoked": (
            all(revocation_results)
            if revocation_results
            else None
        )
    }
