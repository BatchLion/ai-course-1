"""Document loading, cleaning, normalization, chunking, and inventory stats."""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import re
from typing import Iterable


@dataclass(frozen=True)
class ParsedDocument:
    doc_id: str
    source: str
    text: str
    metadata: dict[str, str]


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    text: str
    start: int
    end: int
    metadata: dict[str, str]


def clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _doc_id(source: str, text: str) -> str:
    return hashlib.sha1(f"{source}\0{text}".encode("utf-8")).hexdigest()[:12]


def load_document(path: str | Path) -> ParsedDocument:
    source = Path(path)
    suffix = source.suffix.lower()
    if suffix in {".txt", ".md"}:
        text = source.read_text(encoding="utf-8")
    elif suffix == ".json":
        payload = json.loads(source.read_text(encoding="utf-8"))
        text = json.dumps(payload, ensure_ascii=False, indent=2)
    elif suffix == ".csv":
        with source.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))
        text = "\n".join(" | ".join(cell.strip() for cell in row) for row in rows)
    else:
        raise ValueError(f"unsupported file type: {suffix or '(none)'}")
    cleaned = clean_text(text)
    return ParsedDocument(
        doc_id=_doc_id(source.name, cleaned),
        source=source.name,
        text=cleaned,
        metadata={"suffix": suffix, "encoding": "utf-8"},
    )


def dump_documents(documents: Iterable[ParsedDocument], path: str | Path) -> None:
    Path(path).write_text(
        json.dumps([asdict(document) for document in documents], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def chunk_document(
    document: ParsedDocument,
    *,
    size: int = 180,
    overlap: int = 30,
) -> list[Chunk]:
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("require size > 0 and 0 <= overlap < size")
    chunks: list[Chunk] = []
    cursor = 0
    while cursor < len(document.text):
        hard_end = min(cursor + size, len(document.text))
        end = hard_end
        if hard_end < len(document.text):
            boundary = max(
                document.text.rfind("。", cursor, hard_end),
                document.text.rfind("\n", cursor, hard_end),
            )
            if boundary > cursor + size // 2:
                end = boundary + 1
        text = document.text[cursor:end].strip()
        if text:
            chunk_id = hashlib.sha1(
                f"{document.doc_id}:{cursor}:{end}:{text}".encode("utf-8")
            ).hexdigest()[:14]
            chunks.append(
                Chunk(
                    chunk_id=chunk_id,
                    doc_id=document.doc_id,
                    text=text,
                    start=cursor,
                    end=end,
                    metadata={**document.metadata, "source": document.source},
                )
            )
        if end >= len(document.text):
            break
        cursor = max(end - overlap, cursor + 1)
    return chunks


def asset_report(documents: list[ParsedDocument], chunks: list[Chunk]) -> dict[str, object]:
    lengths = [len(chunk.text) for chunk in chunks]
    return {
        "documents": len(documents),
        "chunks": len(chunks),
        "characters": sum(len(document.text) for document in documents),
        "average_chunk_characters": round(sum(lengths) / len(lengths), 1) if lengths else 0,
        "sources": sorted({document.source for document in documents}),
        "empty_documents": [document.source for document in documents if not document.text],
    }
