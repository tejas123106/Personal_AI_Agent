
import pytest

from backend.config import config

from backend.services.document_security_service import (
    validate_document_security
)


def test_valid_text():

    result = validate_document_security(
        "notes.txt",
        b"Artificial Intelligence"
    )

    assert result == "notes.txt"


def test_valid_csv():

    result = validate_document_security(
        "students.csv",
        b"name,marks\nJohn,90"
    )

    assert result == "students.csv"


def test_empty_document():

    with pytest.raises(ValueError):

        validate_document_security(
            "notes.txt",
            b""
        )


def test_unsupported_extension():

    with pytest.raises(ValueError):

        validate_document_security(
            "program.exe",
            b"test"
        )


def test_fake_pdf():

    with pytest.raises(ValueError):

        validate_document_security(
            "document.pdf",
            b"This is not a PDF"
        )


def test_fake_docx():

    with pytest.raises(ValueError):

        validate_document_security(
            "document.docx",
            b"Invalid Word file"
        )


def test_fake_xlsx():

    with pytest.raises(ValueError):

        validate_document_security(
            "document.xlsx",
            b"Invalid Excel file"
        )


def test_binary_text_file():

    with pytest.raises(ValueError):

        validate_document_security(
            "notes.txt",
            b"hello\x00world"
        )


def test_filename_sanitization():

    result = validate_document_security(
        "../../notes.txt",
        b"Test document"
    )

    assert result == "notes.txt"


def test_oversized_document():

    max_size = (
        config.MAX_DOCUMENT_SIZE_MB
        * 1024
        * 1024
    )

    with pytest.raises(ValueError):

        validate_document_security(
            "large.txt",
            b"a" * (max_size + 1)
        )
