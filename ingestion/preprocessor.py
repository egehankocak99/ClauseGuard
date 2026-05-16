from __future__ import annotations

import re
from typing import List, Tuple


def clean_contract_text(raw_text: str) -> str:
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\x00", "", text)
    text = re.sub(r"[^\x09\x0A\x0D\x20-\x7E\u00A0-\uFFFF]", "", text)
    text = text.strip()
    return text


def detect_sections(text: str) -> List[Tuple[str, str]]:
    section_pattern = re.compile(
        r"^(?:(\d+\.(?:\d+\.)*\s+[A-Z][^\n]{0,80})|([A-Z][A-Z\s]{4,60}))$",
        re.MULTILINE,
    )

    matches = list(section_pattern.finditer(text))
    if not matches:
        return [("FULL_DOCUMENT", text)]

    sections: List[Tuple[str, str]] = []
    for idx, match in enumerate(matches):
        heading = match.group(0).strip()
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        sections.append((heading, body))

    return sections


def chunk_text(text: str, max_chars: int = 12000) -> List[str]:
    if len(text) <= max_chars:
        return [text]

    paragraphs = text.split("\n\n")
    chunks: List[str] = []
    current: List[str] = []
    current_len = 0

    for para in paragraphs:
        para_len = len(para)
        if current_len + para_len > max_chars and current:
            chunks.append("\n\n".join(current))
            current = []
            current_len = 0
        current.append(para)
        current_len += para_len

    if current:
        chunks.append("\n\n".join(current))

    return chunks
