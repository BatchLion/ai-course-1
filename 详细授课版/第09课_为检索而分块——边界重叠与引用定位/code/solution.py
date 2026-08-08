"""第09课：原文位置可逆、heading-aware且不跨文档的稳定分块。"""

from __future__ import annotations

import hashlib
import json
import re


SEPARATOR = re.compile(r"\n{2,}")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def _raw_parts(text: str) -> list[dict]:
    parts = []
    cursor = 0
    for separator in SEPARATOR.finditer(text):
        parts.append((cursor, separator.start()))
        cursor = separator.end()
    parts.append((cursor, len(text)))
    result = []
    for start, end in parts:
        raw = text[start:end]
        if not raw.strip():
            continue
        leading = len(raw) - len(raw.lstrip())
        trailing_end = start + len(raw.rstrip())
        actual_start = start + leading
        result.append(
            {
                "end": trailing_end,
                "start": actual_start,
                "text": text[actual_start:trailing_end],
            }
        )
    return result


def _with_heading_paths(parts: list[dict]) -> list[dict]:
    stack: list[str] = []
    result = []
    for part in parts:
        item = dict(part)
        first_line = item["text"].splitlines()[0]
        match = HEADING.match(first_line)
        if match:
            level = len(match.group(1))
            stack = stack[: level - 1]
            while len(stack) < level - 1:
                stack.append("")
            stack.append(match.group(2).strip())
            item["is_heading"] = True
        else:
            item["is_heading"] = False
        item["heading_path"] = [value for value in stack if value]
        result.append(item)
    return result


def paragraph_chunks(doc: dict, min_size: int = 12, version: str = "paragraph-v2") -> list[dict]:
    if not {"doc_id", "text"} <= doc.keys():
        raise ValueError("doc must contain doc_id and text")
    if min_size <= 0:
        raise ValueError("min_size must be positive")
    text = doc["text"]
    parts = _with_heading_paths(_raw_parts(text))
    merged = []
    index = 0
    while index < len(parts):
        current = dict(parts[index])
        same_next_heading = (
            index + 1 < len(parts)
            and current["heading_path"]
            and current["heading_path"] == parts[index + 1]["heading_path"]
        )
        if len(current["text"]) < min_size and same_next_heading:
            following = parts[index + 1]
            current["end"] = following["end"]
            current["text"] = text[current["start"] : current["end"]]
            current["is_heading"] = current["is_heading"] or following["is_heading"]
            index += 1
        elif (
            len(current["text"]) < min_size
            and merged
            and current["heading_path"]
            and merged[-1]["heading_path"] == current["heading_path"]
        ):
            previous = merged.pop()
            current["start"] = previous["start"]
            current["text"] = text[current["start"] : current["end"]]
            current["is_heading"] = previous["is_heading"] or current["is_heading"]
        merged.append(current)
        index += 1
    result = []
    for item in merged:
        heading_key = "/".join(item["heading_path"])
        identity = (
            f"{doc['doc_id']}|{version}|{min_size}|{heading_key}|"
            f"{item['start']}|{item['end']}"
        )
        result.append(
            {
                "chunk_id": hashlib.sha256(identity.encode("utf-8")).hexdigest()[:16],
                "doc_id": doc["doc_id"],
                "metadata": {
                    "chunker_version": version,
                    "heading_path": item["heading_path"],
                    "min_size": min_size,
                },
                "position": {"end": item["end"], "start": item["start"]},
                "text": text[item["start"] : item["end"]],
            }
        )
    return result


def chunk_documents(documents: list[dict], min_size: int = 12) -> list[dict]:
    return [chunk for document in documents for chunk in paragraph_chunks(document, min_size)]


def main() -> None:
    documents = [
        {
            "doc_id": "refund",
            "text": "# 退款\n\n\n申请退款前请准备订单号和付款凭证。\n\n审核通常需要两个工作日。",
        },
        {"doc_id": "invoice", "text": "# 发票修改\n\n请提供原发票号码和正确抬头。"},
    ]
    chunks = chunk_documents(documents, min_size=8)
    output = {"chunk_count": len(chunks), "chunks": chunks}
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
