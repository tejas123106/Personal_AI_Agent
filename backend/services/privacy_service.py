
from sqlalchemy import select, func

from backend.config import config

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    UserConsent
)

from backend.services.cloud_conversation_service import (
    get_active_user
)


def get_user_consent(telegram_user_id: int):

    with CloudSessionLocal() as db:

        consent = db.execute(
            select(UserConsent)
            .join(
                User,
                UserConsent.user_id == User.id
            )
            .where(
                User.telegram_user_id == telegram_user_id,
                User.is_active.is_(True)
            )
        ).scalar_one_or_none()

        if consent is None:

            return {
                "accepted": False,
                "external_ai_allowed": False
            }

        accepted = (
            consent.policy_version
            == config.PRIVACY_POLICY_VERSION
        )

        return {
            "accepted": accepted,
            "external_ai_allowed": (
                accepted
                and consent.external_ai_allowed
            )
        }


def accept_privacy_policy(
    telegram_user_id: int,
    external_ai_allowed: bool = False
):

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        consent = db.execute(
            select(UserConsent)
            .where(
                UserConsent.user_id == user.id
            )
        ).scalar_one_or_none()

        if consent is None:

            consent = UserConsent(
                user_id=user.id,
                policy_version=config.PRIVACY_POLICY_VERSION,
                external_ai_allowed=external_ai_allowed
            )

            db.add(consent)

        else:

            consent.policy_version = (
                config.PRIVACY_POLICY_VERSION
            )

            consent.external_ai_allowed = (
                external_ai_allowed
            )

            consent.accepted_at = func.now()

        return True


def revoke_external_ai_consent(
    telegram_user_id: int
):

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        consent = db.execute(
            select(UserConsent)
            .where(
                UserConsent.user_id == user.id
            )
        ).scalar_one_or_none()

        if consent is None:
            return False

        consent.external_ai_allowed = False

        return True


def require_external_ai_consent(
    telegram_user_id: int
):

    consent = get_user_consent(
        telegram_user_id
    )

    if not consent["external_ai_allowed"]:

        raise PermissionError(
            "External AI processing is not authorized."
        )
