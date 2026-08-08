"""第08课：保留源证据的幂等清洗、质量门与可追溯去重。"""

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


def content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def clean_record(record: dict) -> dict:
    if not {"doc_id", "source_uri", "text"} <= record.keys():
        raise ValueError("record must contain doc_id, source_uri and text")
    original_text = record["text"]
    cleaned = clean_text(original_text)
    shrink_ratio = 0.0 if not original_text else round(1 - len(cleaned) / len(original_text), 3)
    quality_rules = []
    if not cleaned:
        quality_rules.append("empty_after_clean")
    if shrink_ratio > 0.6:
        quality_rules.append("length_reduction_gt_60_percent")
    return {
        "admitted": not quality_rules,
        "clean_content_hash": content_hash(cleaned),
        "clean_text": cleaned,
        "doc_id": record["doc_id"],
        "original_text": original_text,
        "quality_flag": quality_rules[0] if quality_rules else None,
        "quality_rules": quality_rules,
        "shrink_ratio": shrink_ratio,
        "source_content_hash": content_hash(original_text),
        "source_uri": record["source_uri"],
    }


def analyze_documents(records: list[dict]) -> list[dict]:
    seen: dict[str, dict] = {}
    results = []
    for record in records:
        item = clean_record(record)
        canonical = seen.get(item["clean_content_hash"]) if item["admitted"] else None
        item["duplicate_of"] = canonical["doc_id"] if canonical else None
        item["duplicate_source_uri"] = canonical["source_uri"] if canonical else None
        if item["admitted"] and canonical is None:
            seen[item["clean_content_hash"]] = item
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
