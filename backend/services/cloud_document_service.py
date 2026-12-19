
from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import select

from backend.config import config

from backend.services.document_security_service import (
    validate_document_security
)

from backend.services.rate_limit_service import (
    consume_usage
)

from backend.services.document_quota_service import (
    check_document_quota
)

from backend.services.resource_manager import (
    ai_request_slot
)

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    Document,
    DocumentChunk
)

from backend.services.cloud_storage_service import (
    upload_document,
    delete_document,
    validate_document
)

from backend.services.cloud_embedding_service import (
    generate_embeddings
)

from backend.rag.document_loader import (
    load_document
)

from backend.rag.cloud_text_splitter import (
    split_cloud_documents
)


MAX_CHUNKS = 1000


def get_active_user_id(telegram_user_id: int):

    with CloudSessionLocal() as db:

        user_id = db.execute(
            select(User.id).where(
                User.telegram_user_id == telegram_user_id,
                User.is_active.is_(True)
            )
        ).scalar_one_or_none()

        if user_id is None:

            raise PermissionError(
                "Active user account not found."
            )

        return user_id


def _process_cloud_document(
    telegram_user_id: int,
    filename: str,
    content: bytes
):

    user_id = get_active_user_id(
        telegram_user_id
    )

    extension = validate_document(
        filename,
        content
    )

    safe_filename = Path(
        filename.replace("\\", "/")
    ).name[:255]

    storage_path = None

    try:

        # Extract text using temporary storage
        with TemporaryDirectory() as temp_dir:

            file_path = (
                Path(temp_dir) /
                f"document{extension}"
            )

            file_path.write_bytes(content)

            documents = load_document(
                str(file_path)
            )

            if not documents:

                raise ValueError(
                    "No readable text found."
                )

            chunks = split_cloud_documents(
                documents
            )

        if not chunks:

            raise ValueError(
                "No valid document chunks found."
            )

        if len(chunks) > MAX_CHUNKS:

            raise ValueError(
                "Document contains too many chunks."
            )

        texts = [
            chunk.page_content
            for chunk in chunks
        ]

        embeddings = generate_embeddings(texts)

        if len(embeddings) != len(chunks):

            raise RuntimeError(
                "Embedding count mismatch."
            )

        # Upload original file
        upload_result = upload_document(
            user_id=user_id,
            filename=safe_filename,
            content=content
        )

        storage_path = upload_result[
            "storage_path"
        ]

        # Store metadata and embeddings
        with CloudSessionLocal.begin() as db:

            active_user = db.execute(
                select(User.id).where(
                    User.id == user_id,
                    User.is_active.is_(True)
                ).with_for_update()
            ).scalar_one_or_none()

            if active_user is None:

                raise PermissionError(
                    "User account is inactive."
                )

            document = Document(
                user_id=user_id,
                filename=safe_filename,
                file_type=extension.lstrip("."),
                file_size=len(content),
                storage_path=storage_path,
                status="ready",
                total_chunks=len(chunks),
                embedding_model=(
                    config.CLOUD_EMBEDDING_MODEL
                )
            )

            db.add(document)
            db.flush()

            document_id = document.id

            for index, chunk in enumerate(chunks):

                metadata = {
                    "source": safe_filename
                }

                for key in ("page", "sheet"):

                    value = chunk.metadata.get(key)

                    if isinstance(value, (str, int)):

                        metadata[key] = value

                db.add(
                    DocumentChunk(
                        document_id=document_id,
                        chunk_index=index,
                        content=chunk.page_content,
                        embedding=embeddings[index],
                        chunk_metadata=metadata
                    )
                )

        return {
            "document_id": document_id,
            "filename": safe_filename,
            "total_chunks": len(chunks),
            "status": "ready"
        }

    except Exception:

        # Best-effort cleanup if processing fails
        if storage_path:

            try:

                delete_document(
                    user_id,
                    storage_path
                )

            except Exception:

                print(
                    "Cloud storage cleanup failed."
                )

        raise


def process_cloud_document(
    telegram_user_id: int,
    filename: str,
    content: bytes
):

    safe_filename = validate_document_security(
        filename,
        content
    )

    with ai_request_slot(telegram_user_id):

        check_document_quota(
            telegram_user_id,
            len(content)
        )

        consume_usage(
            telegram_user_id,
            "upload"
        )

        return _process_cloud_document(
            telegram_user_id,
            safe_filename,
            content
        )
