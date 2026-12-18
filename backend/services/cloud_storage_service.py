
from pathlib import PurePosixPath
from uuid import uuid4

from backend.config import config

from backend.database.storage_connection import (
    get_storage_client
)


ALLOWED_FILE_TYPES = {
    ".pdf": "application/pdf",

    ".docx": (
        "application/vnd.openxmlformats-"
        "officedocument.wordprocessingml.document"
    ),

    ".txt": "text/plain",

    ".csv": "text/csv",

    ".xlsx": (
        "application/vnd.openxmlformats-"
        "officedocument.spreadsheetml.sheet"
    )
}


MAX_FILE_SIZE = (
    config.MAX_DOCUMENT_SIZE_MB * 1024 * 1024
)


def validate_document(
    filename: str,
    content: bytes
):

    if not filename:

        raise ValueError(
            "Filename is required."
        )

    if not content:

        raise ValueError(
            "Document cannot be empty."
        )

    if len(content) > MAX_FILE_SIZE:

        raise ValueError(
            "Document exceeds maximum file size."
        )

    extension = PurePosixPath(
        filename
    ).suffix.lower()

    if extension not in ALLOWED_FILE_TYPES:

        raise ValueError(
            "Unsupported document type."
        )

    return extension


def get_document_bucket():

    client = get_storage_client()

    return client.storage.from_(
        config.SUPABASE_STORAGE_BUCKET
    )


def validate_storage_path(
    user_id: int,
    storage_path: str
):

    if not isinstance(user_id, int) or user_id <= 0:

        raise ValueError("Invalid user ID.")

    parts = storage_path.split("/")

    if (
        len(parts) != 2
        or parts[0] != str(user_id)
        or not parts[1]
        or parts[1] in (".", "..")
        or "\\" in storage_path
    ):

        raise PermissionError(
            "Document access denied."
        )


def upload_document(
    user_id: int,
    filename: str,
    content: bytes
):

    if not isinstance(user_id, int) or user_id <= 0:

        raise ValueError("Invalid user ID.")

    extension = validate_document(
        filename,
        content
    )

    unique_filename = (
        f"{uuid4().hex}{extension}"
    )

    storage_path = (
        f"{user_id}/{unique_filename}"
    )

    bucket = get_document_bucket()

    bucket.upload(
        path=storage_path,
        file=content,
        file_options={
            "content-type": ALLOWED_FILE_TYPES[
                extension
            ],
            "upsert": "false"
        }
    )

    return {
        "filename": filename,
        "storage_path": storage_path,
        "file_type": extension.lstrip("."),
        "file_size": len(content),
        "status": "uploaded"
    }


def download_document(
    user_id: int,
    storage_path: str
):

    validate_storage_path(
        user_id,
        storage_path
    )

    bucket = get_document_bucket()

    return bucket.download(
        storage_path
    )


def delete_document(
    user_id: int,
    storage_path: str
):

    validate_storage_path(
        user_id,
        storage_path
    )

    bucket = get_document_bucket()

    return bucket.remove(
        [storage_path]
    )


def list_user_documents(user_id: int):

    if not isinstance(user_id, int) or user_id <= 0:

        raise ValueError("Invalid user ID.")

    bucket = get_document_bucket()

    return bucket.list(
        path=str(user_id),
        options={
            "limit": 100,
            "offset": 0
        }
    )
