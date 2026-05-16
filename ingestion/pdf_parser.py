from __future__ import annotations

import io
from typing import Dict, Any

import fitz


def extract_text_from_pdf(file_path: str) -> Dict[str, Any]:
    try:
        doc = fitz.open(file_path)
    except Exception as exc:
        raise ValueError(f"Could not open PDF file: {exc}") from exc

    if doc.is_encrypted:
        raise ValueError(
            "The uploaded PDF is encrypted. Please provide an unencrypted version."
        )

    pages: list[str] = []
    for page in doc:
        pages.append(page.get_text("text"))

    full_text = "\n\n".join(pages)
    metadata = doc.metadata or {}
    page_count = doc.page_count
    doc.close()

    return {
        "text": full_text,
        "page_count": page_count,
        "metadata": metadata,
    }


def extract_text_from_bytes(data: bytes, filename: str) -> Dict[str, Any]:
    try:
        doc = fitz.open(stream=io.BytesIO(data), filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Could not parse PDF from uploaded bytes: {exc}") from exc

    if doc.is_encrypted:
        raise ValueError(
            "The uploaded PDF is encrypted. Please provide an unencrypted version."
        )

    pages: list[str] = []
    for page in doc:
        pages.append(page.get_text("text"))

    full_text = "\n\n".join(pages)
    metadata = doc.metadata or {}
    page_count = doc.page_count
    doc.close()

    return {
        "text": full_text,
        "page_count": page_count,
        "metadata": metadata,
    }
