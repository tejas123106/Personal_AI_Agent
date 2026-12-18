
from sqlalchemy import select, func

from backend.config import config

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    Document
)

from backend.services.cloud_conversation_service import (
    get_active_user
)

from backend.services.rate_limit_service import (
    RateLimitExceeded
)


def check_document_quota(
    telegram_user_id: int,
    incoming_file_size: int
):

    if incoming_file_size <= 0:
        raise ValueError("Invalid file size.")

    max_storage_bytes = (
        config.MAX_USER_STORAGE_MB
        * 1024 * 1024
    )

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        count, total_size = db.execute(
            select(
                func.count(Document.id),
                func.coalesce(
                    func.sum(Document.file_size),
                    0
                )
            )
            .where(
                Document.user_id == user.id
            )
        ).one()

        if count >= config.MAX_USER_DOCUMENTS:

            raise RateLimitExceeded(
                "Maximum document count reached. "
                "Delete an existing document first."
            )

        if (
            total_size + incoming_file_size
            > max_storage_bytes
        ):

            raise RateLimitExceeded(
                "Document storage limit reached."
            )

        return True


def get_document_usage(
    telegram_user_id: int
):

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        count, total_size = db.execute(
            select(
                func.count(Document.id),
                func.coalesce(
                    func.sum(Document.file_size),
                    0
                )
            )
            .where(
                Document.user_id == user.id
            )
        ).one()

        return {
            "documents": count,
            "document_limit":
                config.MAX_USER_DOCUMENTS,
            "storage_mb": round(
                total_size / (1024 * 1024), 2
            ),
            "storage_limit_mb":
                config.MAX_USER_STORAGE_MB
        }
