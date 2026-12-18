
from sqlalchemy import select, delete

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


def document_to_dict(document):

    return {
        "document_id": document.id,
        "filename": document.filename,
        "file_type": document.file_type,
        "file_size": document.file_size,
        "total_chunks": document.total_chunks,
        "status": document.status,
        "created_at": document.created_at
    }


def list_documents(
    telegram_user_id: int,
    limit: int = 20,
    offset: int = 0
):

    limit = max(1, min(limit, 50))
    offset = max(0, offset)

    with CloudSessionLocal() as db:

        documents = db.execute(
            select(Document)
            .join(
                User,
                Document.user_id == User.id
            )
            .where(
                User.telegram_user_id
                == telegram_user_id,
                User.is_active.is_(True)
            )
            .order_by(
                Document.created_at.desc(),
                Document.id.desc()
            )
            .limit(limit)
            .offset(offset)
        ).scalars().all()

        return [
            document_to_dict(document)
            for document in documents
        ]


def get_document_details(
    telegram_user_id: int,
    document_id: int
):

    with CloudSessionLocal() as db:

        document = db.execute(
            select(Document)
            .join(
                User,
                Document.user_id == User.id
            )
            .where(
                User.telegram_user_id
                == telegram_user_id,
                User.is_active.is_(True),
                Document.id == document_id
            )
        ).scalar_one_or_none()

        if document is None:
            return None

        return document_to_dict(document)


def remove_user_document(
    telegram_user_id: int,
    document_id: int
):

    # Mark the document as unavailable for retrieval.
    with CloudSessionLocal.begin() as db:

        document = db.execute(
            select(Document)
            .join(
                User,
                Document.user_id == User.id
            )
            .where(
                User.telegram_user_id
                == telegram_user_id,
                User.is_active.is_(True),
                Document.id == document_id
            )
            .with_for_update()
        ).scalar_one_or_none()

        if document is None:
            return False

        document.status = "deleting"

        user_id = document.user_id
        storage_path = document.storage_path

    # Remove the original file from Supabase Storage.
    if storage_path:

        delete_storage_document(
            user_id,
            storage_path
        )

    # Delete the database record.
    # Document chunks are deleted by CASCADE.
    with CloudSessionLocal.begin() as db:

        db.execute(
            delete(Document).where(
                Document.id == document_id,
                Document.user_id == user_id,
                Document.status == "deleting"
            )
        )

    return True
