
import io
import zipfile

from pathlib import Path

from backend.config import config


ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
    ".csv",
    ".xlsx"
}

MAX_UNCOMPRESSED_SIZE = 100 * 1024 * 1024
MAX_ZIP_ENTRIES = 5000


def validate_office_document(content, extension):

    try:

        with zipfile.ZipFile(io.BytesIO(content)) as archive:

            entries = archive.infolist()

            if len(entries) > MAX_ZIP_ENTRIES:

                raise ValueError(
                    "Document contains too many internal files."
                )

            total_size = sum(
                entry.file_size
                for entry in entries
            )

            if total_size > MAX_UNCOMPRESSED_SIZE:

                raise ValueError(
                    "Uncompressed document is too large."
                )

            for entry in entries:

                if entry.flag_bits & 0x1:

                    raise ValueError(
                        "Encrypted documents are not supported."
                    )

            names = set(archive.namelist())

            if "[Content_Types].xml" not in names:

                raise ValueError(
                    "Invalid Microsoft Office document."
                )

            if extension == ".docx":

                if "word/document.xml" not in names:

                    raise ValueError(
                        "Invalid Word document."
                    )

            elif extension == ".xlsx":

                if "xl/workbook.xml" not in names:

                    raise ValueError(
                        "Invalid Excel document."
                    )

    except zipfile.BadZipFile as exc:

        raise ValueError(
            "Invalid or corrupted Office document."
        ) from exc


def validate_document_security(
    filename: str,
    content: bytes
):

    if not filename or not filename.strip():

        raise ValueError("Invalid filename.")

    if not content:

        raise ValueError("Document is empty.")

    safe_filename = Path(
        filename.replace("\\", "/")
    ).name

    if not safe_filename or len(safe_filename) > 255:

        raise ValueError("Invalid filename length.")

    extension = Path(
        safe_filename
    ).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise ValueError(
            "Unsupported file format."
        )

    max_size = (
        config.MAX_DOCUMENT_SIZE_MB
        * 1024
        * 1024
    )

    if len(content) > max_size:

        raise ValueError(
            f"Maximum file size is "
            f"{config.MAX_DOCUMENT_SIZE_MB} MB."
        )

    if extension == ".pdf":

        if not content.startswith(b"%PDF-"):

            raise ValueError(
                "Invalid PDF file."
            )

    elif extension in {".docx", ".xlsx"}:

        validate_office_document(
            content,
            extension
        )

    elif extension in {".txt", ".csv"}:

        if b"\x00" in content:

            raise ValueError(
                "Invalid text document."
            )

        try:

            content.decode("utf-8-sig")

        except UnicodeDecodeError as exc:

            raise ValueError(
                "Only UTF-8 text files are supported."
            ) from exc

    return safe_filename
