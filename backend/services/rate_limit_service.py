
from datetime import datetime, timezone

from sqlalchemy import select

from sqlalchemy.dialects.postgresql import insert

from backend.config import config

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    UserUsage,
    GlobalUsage
)

from backend.services.cloud_conversation_service import (
    get_active_user
)


class RateLimitExceeded(Exception):
    pass


def get_today():

    return datetime.now(timezone.utc).date()


def get_feature_limits():

    return {
        "chat": config.DAILY_CHAT_LIMIT,
        "search": config.DAILY_SEARCH_LIMIT,
        "youtube": config.DAILY_YOUTUBE_LIMIT,
        "rag": config.DAILY_RAG_LIMIT,
        "summary": config.DAILY_SUMMARY_LIMIT,
        "upload": config.DAILY_UPLOAD_LIMIT,
        "gmail": config.DAILY_GMAIL_LIMIT,
        "calendar": config.DAILY_CALENDAR_LIMIT
    }


def consume_usage(
    telegram_user_id: int,
    feature: str,
    amount: int = 1
):

    limits = get_feature_limits()

    if feature not in limits:
        raise ValueError("Unknown feature.")

    if amount < 1:
        raise ValueError("Invalid usage amount.")

    if not config.RATE_LIMIT_ENABLED:
        return True

    limit = limits[feature]

    if amount > limit:

        raise RateLimitExceeded(
            f"Daily {feature} limit reached."
        )

    today = get_today()

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        statement = insert(UserUsage).values(
            user_id=user.id,
            usage_date=today,
            feature=feature,
            request_count=amount
        )

        statement = statement.on_conflict_do_update(
            index_elements=[
                UserUsage.user_id,
                UserUsage.usage_date,
                UserUsage.feature
            ],
            set_={
                "request_count":
                    UserUsage.request_count + amount
            },
            where=(
                UserUsage.request_count + amount
                <= limit
            )
        ).returning(UserUsage.request_count)

        count = db.execute(
            statement
        ).scalar_one_or_none()

        if count is None:

            raise RateLimitExceeded(
                f"Daily {feature} limit reached. "
                "Try again after 00:00 UTC."
            )

        return {
            "feature": feature,
            "used": count,
            "limit": limit,
            "remaining": limit - count
        }


def consume_global_llm_usage():

    if not config.RATE_LIMIT_ENABLED:
        return True

    limit = config.GLOBAL_DAILY_LLM_LIMIT

    if limit < 1:

        raise RateLimitExceeded(
            "Cloud AI is currently unavailable."
        )

    with CloudSessionLocal.begin() as db:

        statement = insert(GlobalUsage).values(
            usage_date=get_today(),
            feature="llm",
            request_count=1
        )

        statement = statement.on_conflict_do_update(
            index_elements=[
                GlobalUsage.usage_date,
                GlobalUsage.feature
            ],
            set_={
                "request_count":
                    GlobalUsage.request_count + 1
            },
            where=(
                GlobalUsage.request_count < limit
            )
        ).returning(GlobalUsage.request_count)

        count = db.execute(
            statement
        ).scalar_one_or_none()

        if count is None:

            raise RateLimitExceeded(
                "The shared daily AI limit "
                "has been reached."
            )

        return True


def get_user_usage(telegram_user_id: int):

    limits = get_feature_limits()

    with CloudSessionLocal() as db:

        rows = db.execute(
            select(
                UserUsage.feature,
                UserUsage.request_count
            )
            .join(
                User,
                UserUsage.user_id == User.id
            )
            .where(
                User.telegram_user_id
                == telegram_user_id,
                User.is_active.is_(True),
                UserUsage.usage_date == get_today()
            )
        ).all()

    usage = dict(rows)

    return {
        feature: {
            "used": usage.get(feature, 0),
            "limit": limit,
            "remaining": max(
                0,
                limit - usage.get(feature, 0)
            )
        }
        for feature, limit in limits.items()
    }
