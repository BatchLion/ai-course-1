"""第25课：数据审计、Group Split、简单 Baseline 与可复现 run manifest。"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict


def normalize_text(text: str) -> str:
    return " ".join(text.lower().split())


def dataset_hash(records: list[dict[str, str]]) -> str:
    payload = json.dumps(sorted(records, key=lambda row: row["id"]), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def audit_records(records: list[dict[str, str]]) -> dict[str, object]:
    by_text: dict[str, list[dict[str, str]]] = defaultdict(list)
    pii_ids: list[str] = []
    for record in records:
        by_text[normalize_text(record["text"])].append(record)
        if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", record["text"]):
            pii_ids.append(record["id"])
    duplicate_groups = [sorted(row["id"] for row in group) for group in by_text.values() if len(group) > 1]
    conflicts = [
        sorted(row["id"] for row in group)
        for group in by_text.values()
        if len({row["label"] for row in group}) > 1
    ]
    return {
        "conflicting_label_groups": sorted(conflicts),
        "duplicate_groups": sorted(duplicate_groups),
        "pii_ids": sorted(pii_ids),
        "record_count": len(records),
    }


def validate_dataset(records: list[dict[str, str]]) -> None:
    ids = [record["id"] for record in records]
    if len(ids) != len(set(ids)):
        raise ValueError("DUPLICATE_RECORD_ID")
    audit = audit_records(records)
    if audit["conflicting_label_groups"]:
        raise ValueError("CONFLICTING_LABELS")


def group_split(records: list[dict[str, str]], seed: int = 17) -> dict[str, list[dict[str, str]]]:
    validate_dataset(records)
    groups = sorted({record["group_id"] for record in records}, key=lambda group: hashlib.sha256(f"{seed}|{group}".encode()).hexdigest())
    if len(groups) < 3:
        raise ValueError("AT_LEAST_THREE_GROUPS_REQUIRED")
    train_count = max(1, round(len(groups) * 0.67))
    valid_count = max(1, round(len(groups) * 0.17))
    if train_count + valid_count >= len(groups):
        train_count = len(groups) - 2
        valid_count = 1
    assignment = {
        **{group: "train" for group in groups[:train_count]},
        **{group: "valid" for group in groups[train_count:train_count + valid_count]},
        **{group: "test" for group in groups[train_count + valid_count:]},
    }
    result = {"test": [], "train": [], "valid": []}
    for record in sorted(records, key=lambda row: row["id"]):
        result[assignment[record["group_id"]]].append(record)
    return result


class KeywordBaseline:
    def __init__(self) -> None:
        self.token_label_counts: dict[str, Counter[str]] = defaultdict(Counter)
        self.label_counts: Counter[str] = Counter()

    def fit(self, records: list[dict[str, str]]) -> None:
        if not records:
            raise ValueError("TRAIN_SET_EMPTY")
        for record in records:
            label = record["label"]
            self.label_counts[label] += 1
            for token in set(re.findall(r"[a-z]+", record["text"].lower())):
                self.token_label_counts[token][label] += 1

    def predict(self, text: str) -> str:
        if not self.label_counts:
            raise RuntimeError("MODEL_NOT_FITTED")
        scores = Counter(self.label_counts)
        for token in set(re.findall(r"[a-z]+", text.lower())):
            scores.update(self.token_label_counts.get(token, {}))
        return sorted(scores, key=lambda label: (-scores[label], label))[0]


def build_manifest(records: list[dict[str, str]], split: dict[str, list[dict[str, str]]], seed: int) -> dict[str, object]:
    core = {
        "dataset_hash": dataset_hash(records),
        "label_mapping": sorted({record["label"] for record in records}),
        "seed": seed,
        "split_strategy": "group_id_hash",
        "train_ids": [record["id"] for record in split["train"]],
    }
    run_id = "run_" + hashlib.sha256(json.dumps(core, sort_keys=True).encode()).hexdigest()[:10]
    return {**core, "run_id": run_id}


def demo_data() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    clean = [
        {"id": "r01", "group_id": "g1", "label": "refund", "text": "refund request pending"},
        {"id": "r02", "group_id": "g1", "label": "refund", "text": "refund amount question"},
        {"id": "r03", "group_id": "g2", "label": "complaint", "text": "angry complaint delivery"},
        {"id": "r04", "group_id": "g2", "label": "complaint", "text": "complaint about service"},
        {"id": "r05", "group_id": "g3", "label": "policy", "text": "policy deadline question"},
        {"id": "r06", "group_id": "g3", "label": "policy", "text": "warranty policy details"},
        {"id": "r07", "group_id": "g4", "label": "refund", "text": "request remaining refund"},
        {"id": "r08", "group_id": "g4", "label": "refund", "text": "refund was late"},
        {"id": "r09", "group_id": "g5", "label": "complaint", "text": "service complaint unresolved"},
        {"id": "r10", "group_id": "g5", "label": "complaint", "text": "angry customer response"},
        {"id": "r11", "group_id": "g6", "label": "policy", "text": "return policy scope"},
        {"id": "r12", "group_id": "g6", "label": "policy", "text": "policy eligibility rule"},
    ]
    raw = clean + [
        {"id": "r13", "group_id": "g7", "label": "refund", "text": "refund request pending"},
        {"id": "r14", "group_id": "g7", "label": "refund", "text": "email alice@example.com for refund"},
    ]
    return raw, clean


def main() -> None:
    raw, clean = demo_data()
    split = group_split(clean, seed=17)
    model = KeywordBaseline()
    model.fit(split["train"])
    output = {
        "raw_audit": audit_records(raw),
        "manifest": build_manifest(clean, split, 17),
        "prediction": {"label": model.predict("refund request status"), "text": "refund request status"},
        "split": {
            name: {"groups": sorted({row["group_id"] for row in rows}), "records": len(rows)}
            for name, rows in sorted(split.items())
        },
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
