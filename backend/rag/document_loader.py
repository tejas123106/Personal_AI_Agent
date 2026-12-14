
from pathlib import Path

import pandas as pd
from pypdf import PdfReader
from docx import Document as WordDocument
from langchain_core.documents import Document


def load_document(file_path: str, source_name: str = None):

    path = Path(file_path)
    extension = path.suffix.lower()
    source = source_name or path.name

    documents = []

    # PDF documents
    if extension == ".pdf":

        reader = PdfReader(file_path)

        for index, page in enumerate(reader.pages):

            text = page.extract_text() or ""

            if text.strip():

                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": source,
                            "page": index + 1
                        }
                    )
                )

    # Word documents
    elif extension == ".docx":

        doc = WordDocument(file_path)

        text = "\n".join(
            paragraph.text
            for paragraph in doc.paragraphs
        )

        documents.append(
            Document(
                page_content=text,
                metadata={"source": source}
            )
        )

    # Text documents
    elif extension == ".txt":

        text = path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        documents.append(
            Document(
                page_content=text,
                metadata={"source": source}
            )
        )

    # CSV documents
    elif extension == ".csv":

        df = pd.read_csv(file_path)

        documents.append(
            Document(
                page_content=df.to_csv(index=False),
                metadata={"source": source}
            )
        )

    # Excel documents
    elif extension == ".xlsx":

        sheets = pd.read_excel(
            file_path,
            sheet_name=None
        )

        for sheet_name, df in sheets.items():

            documents.append(
                Document(
                    page_content=df.to_csv(index=False),
                    metadata={
                        "source": source,
                        "sheet": sheet_name
                    }
                )
            )

    else:

        raise ValueError(
            f"Unsupported file type: {extension}"
        )

    documents = [
        doc for doc in documents
        if doc.page_content.strip()
    ]

    if not documents:
        raise ValueError(
            "No readable text found in the document."
        )

    return documents
