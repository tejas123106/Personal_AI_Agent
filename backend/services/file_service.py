
from pathlib import Path
from uuid import uuid4

from backend.rag.document_loader import load_document
from backend.rag.text_splitter import split_documents
from backend.rag.vector_store import store_documents


BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = BASE_DIR / "data" / "documents"

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
    ".csv",
    ".xlsx"
}

MAX_FILE_SIZE = 20 * 1024 * 1024


def process_uploaded_file(
    filename: str,
    content: bytes,
    thread_id: str
):

    original_name = Path(filename).name

    extension = Path(
        original_name
    ).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise ValueError(
            "Unsupported document format."
        )

    if len(content) > MAX_FILE_SIZE:

        raise ValueError(
            "Maximum file size is 20 MB."
        )

    unique_name = f"{uuid4().hex}{extension}"

    file_path = UPLOAD_DIR / unique_name

    file_path.write_bytes(content)

    try:

        documents = load_document(
            str(file_path),
            source_name=original_name
        )

        chunks = split_documents(documents)

        chunk_count = store_documents(
            chunks,
            thread_id
        )

        return {
            "filename": original_name,
            "chunks": chunk_count,
            "thread_id": thread_id,
            "status": "success"
        }

    except Exception:

        file_path.unlink(missing_ok=True)

        raise
