
from sqlalchemy import select, delete

from backend.services.telegram_update_service import (
    clear_user_telegram_updates
)

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    Document
)

from backend.services.cloud_storage_service import (
    delete_document as delete_storage_document
)

from backend.services.resource_manager import (
    ai_request_slot
)


def delete_user_account(telegram_user_id: int):

    with ai_request_slot(telegram_user_id):

        # Step 1: Disable the account and collect
        # its document storage paths.

        with CloudSessionLocal.begin() as db:

            user = db.execute(

                select(User).where(
                    User.telegram_user_id == telegram_user_id
                ).with_for_update()

            ).scalar_one_or_none()

            if user is None:

                clear_user_telegram_updates(
                    telegram_user_id
                )

                return {
                    "status": "not_found",
                    "deleted_documents": 0
                }

            user_id = user.id

            user.is_active = False

            storage_paths = db.execute(

                select(Document.storage_path).where(
                    Document.user_id == user_id,
                    Document.storage_path.is_not(None)
                )

            ).scalars().all()

        # Step 2: Clear stored Telegram message payloads.

        clear_user_telegram_updates(
            telegram_user_id
        )

        # Step 3: Remove stored document files.

        deleted_documents = 0

        for storage_path in storage_paths:

            delete_storage_document(
                user_id,
                storage_path
            )

            deleted_documents += 1

        # Step 4: Delete the account and related
        # database records using FK cascades.

        with CloudSessionLocal.begin() as db:

            db.execute(

                delete(User).where(
                    User.id == user_id,
                    User.telegram_user_id == telegram_user_id,
                    User.is_active.is_(False)
                )

            )

        return {
            "status": "deleted",
            "deleted_documents": deleted_documents
        }
