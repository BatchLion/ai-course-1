"""第08课：幂等清洗、质量缩减标记和可追溯去重。"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata


CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    value = text.lstrip("\ufeff")
    value = unicodedata.normalize("NFKC", value)
    value = CONTROL.sub("", value)
    value = "\n".join(line.rstrip() for line in value.splitlines())
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def clean_record(record: dict) -> dict:
    if not {"doc_id", "source_uri", "text"} <= record.keys():
        raise ValueError("record must contain doc_id, source_uri and text")
    original = record["text"]
    cleaned = clean_text(original)
    shrink_ratio = 0.0 if not original else round(1 - len(cleaned) / len(original), 3)
    return {
        "clean_text": cleaned,
        "content_hash": hashlib.sha256(cleaned.encode("utf-8")).hexdigest(),
        "doc_id": record["doc_id"],
        "quality_flag": "excessive_shrink" if shrink_ratio > 0.6 else None,
        "shrink_ratio": shrink_ratio,
        "source_uri": record["source_uri"],
    }


def analyze_documents(records: list[dict]) -> list[dict]:
    seen: dict[str, dict] = {}
    results = []
    for record in records:
        item = clean_record(record)
        original = seen.get(item["content_hash"])
        item["duplicate_of"] = original["doc_id"] if original else None
        item["duplicate_source_uri"] = original["source_uri"] if original else None
        if original is None:
            seen[item["content_hash"]] = item
        results.append(item)
    return results


def main() -> None:
    records = [
        {"doc_id": "d1", "source_uri": "a.md", "text": "\ufeff退款　材料\n\n\n见清单\x00"},
        {"doc_id": "d2", "source_uri": "copy.md", "text": "退款 材料\n\n见清单"},
        {"doc_id": "d3", "source_uri": "damaged.txt", "text": "\x00\x01\x02\x03\x04\x05\x06\x07有效"},
    ]
    output = {"documents": analyze_documents(records)}
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
