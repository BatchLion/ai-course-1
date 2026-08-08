"""第25课：绑定数据、切分、特征、代码与依赖的可复现分类流水线。"""

from __future__ import annotations

import copy
import hashlib
import json
import math
from collections import Counter, defaultdict


DATASET = [
    {"id": "T1", "label": "refund", "text": "申请 退款"},
    {"id": "T2", "label": "refund", "text": "退款 失败"},
    {"id": "T3", "label": "shipping", "text": "物流 延迟"},
    {"id": "T4", "label": "shipping", "text": "包裹 未到"},
    {"id": "T5", "label": "billing", "text": "发票 错误"},
    {"id": "T6", "label": "billing", "text": "扣款 重复"},
    {"id": "V1", "label": "refund", "text": "退款 进度"},
    {"id": "V2", "label": "shipping", "text": "物流 查询"},
    {"id": "V3", "label": "billing", "text": "发票 开具"},
    {"id": "E1", "label": "refund", "text": "我要 退款"},
    {"id": "E2", "label": "shipping", "text": "包裹 延迟"},
    {"id": "E3", "label": "billing", "text": "重复 扣款"},
]
SPLIT_IDS = {
    "test": ["E1", "E2", "E3"],
    "train": ["T1", "T2", "T3", "T4", "T5", "T6"],
    "validation": ["V1", "V2", "V3"],
}
LABEL_MAP = {"billing": 0, "refund": 1, "shipping": 2}
DEFAULT_MODEL_CONFIG = {"algorithm": "multinomial_naive_bayes", "alpha": 1.0, "prior": "empirical"}
FEATURE_CONFIG = {"lowercase_ascii": True, "min_token_count": 1, "tokenizer": "whitespace_v1"}
DEPENDENCY_LOCK = {"python_compat": "3.11", "runtime": "stdlib", "runtime_api": "1"}
CODE_VERSION = "lesson25.pipeline.v3"


def canonical_hash(value: object) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def tokenize(text: str) -> list[str]:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("EMPTY_TEXT")
    return text.lower().split()


def validate_dataset_and_splits(records: list[dict[str, str]], split_ids: dict[str, list[str]]) -> None:
    if set(split_ids) != {"train", "validation", "test"}:
        raise ValueError("REQUIRED_SPLITS_MISSING")
    ids = [record.get("id") for record in records]
    if not ids or len(ids) != len(set(ids)) or any(not isinstance(item, str) or not item for item in ids):
        raise ValueError("DUPLICATE_OR_EMPTY_DATASET_ID")
    assigned = [item for split_name in ("train", "validation", "test") for item in split_ids[split_name]]
    if len(assigned) != len(set(assigned)):
        raise ValueError("SPLIT_LEAKAGE")
    if set(assigned) != set(ids):
        raise ValueError("SPLIT_COVERAGE_MISMATCH")
    if any(not split_ids[name] for name in split_ids):
        raise ValueError("EMPTY_SPLIT")
    labels = {record.get("label") for record in records}
    if labels != set(LABEL_MAP):
        raise ValueError("LABEL_MAP_MISMATCH")


def train_model(
    records: list[dict[str, str]],
    train_ids: list[str],
    model_config: dict[str, object],
) -> dict[str, object]:
    if set(model_config) != {"algorithm", "alpha", "prior"} or model_config["algorithm"] != "multinomial_naive_bayes":
        raise ValueError("MODEL_CONFIG_NOT_SUPPORTED")
    alpha = model_config["alpha"]
    if not isinstance(alpha, (int, float)) or isinstance(alpha, bool) or not math.isfinite(float(alpha)) or float(alpha) <= 0:
        raise ValueError("INVALID_ALPHA")
    by_id = {record["id"]: record for record in records}
    label_docs: Counter[str] = Counter()
    token_counts: dict[str, Counter[str]] = defaultdict(Counter)
    vocabulary: set[str] = set()
    for record_id in train_ids:
        record = by_id[record_id]
        label_docs[record["label"]] += 1
        tokens = tokenize(record["text"])
        token_counts[record["label"]].update(tokens)
        vocabulary.update(tokens)
    return {
        "alpha": float(alpha),
        "label_doc_counts": {label: label_docs[label] for label in sorted(LABEL_MAP)},
        "token_counts": {label: dict(sorted(token_counts[label].items())) for label in sorted(LABEL_MAP)},
        "vocabulary": sorted(vocabulary),
    }


def _split_hash(records_by_id: dict[str, dict[str, str]], ids: list[str]) -> str:
    return canonical_hash([records_by_id[record_id] for record_id in ids])


def build_manifest(
    records: list[dict[str, str]],
    split_ids: dict[str, list[str]],
    *,
    model_config: dict[str, object] | None = None,
) -> tuple[dict[str, object], dict[str, object]]:
    validate_dataset_and_splits(records, split_ids)
    config = copy.deepcopy(model_config or DEFAULT_MODEL_CONFIG)
    model = train_model(records, split_ids["train"], config)
    records_by_id = {record["id"]: record for record in records}
    core = {
        "code_version": CODE_VERSION,
        "dataset_sha256": canonical_hash(sorted(records, key=lambda item: item["id"])),
        "dependencies": copy.deepcopy(DEPENDENCY_LOCK),
        "feature_config": copy.deepcopy(FEATURE_CONFIG),
        "label_map": copy.deepcopy(LABEL_MAP),
        "model_artifact_sha256": canonical_hash(model),
        "model_config": config,
        "seed": 20260808,
        "split_strategy": "fixed_stratified_ids_v1",
        "splits": {
            name: {"ids": list(split_ids[name]), "sha256": _split_hash(records_by_id, split_ids[name])}
            for name in ("train", "validation", "test")
        },
    }
    return {**core, "run_id": "run_" + canonical_hash(core)[:16]}, model


def validate_manifest(manifest: dict[str, object], records: list[dict[str, str]]) -> None:
    required = {
        "code_version", "dataset_sha256", "dependencies", "feature_config", "label_map",
        "model_artifact_sha256", "model_config", "run_id", "seed", "split_strategy", "splits",
    }
    if set(manifest) != required:
        raise ValueError("MANIFEST_FIELDS_MISMATCH")
    split_ids = {name: list(manifest["splits"][name]["ids"]) for name in ("train", "validation", "test")}
    validate_dataset_and_splits(records, split_ids)
    rebuilt, model = build_manifest(records, split_ids, model_config=dict(manifest["model_config"]))
    if rebuilt != manifest or canonical_hash(model) != manifest["model_artifact_sha256"]:
        raise ValueError("MANIFEST_PROVENANCE_MISMATCH")


class ClassifierAdapter:
    """所有分类器统一输出标签、全量概率、置信度及版本。"""

    def __init__(self, model: dict[str, object], manifest: dict[str, object]) -> None:
        self.model = copy.deepcopy(model)
        self.model_version = str(manifest["run_id"])
        self.threshold_version = "argmax-v1"

    def predict(self, text: str) -> dict[str, object]:
        tokens = tokenize(text)
        vocabulary = set(self.model["vocabulary"])
        alpha = float(self.model["alpha"])
        total_docs = sum(self.model["label_doc_counts"].values())
        scores: dict[str, float] = {}
        for label in sorted(LABEL_MAP):
            doc_count = self.model["label_doc_counts"][label]
            score = math.log(doc_count / total_docs)
            counts = self.model["token_counts"][label]
            denominator = sum(counts.values()) + alpha * len(vocabulary)
            for token in tokens:
                if token in vocabulary:
                    score += math.log((counts.get(token, 0) + alpha) / denominator)
            scores[label] = score
        peak = max(scores.values())
        weights = {label: math.exp(score - peak) for label, score in scores.items()}
        total = sum(weights.values())
        labels = sorted(weights)
        probabilities: dict[str, float] = {}
        for label in labels[:-1]:
            probabilities[label] = round(weights[label] / total, 6)
        probabilities[labels[-1]] = round(1.0 - sum(probabilities.values()), 6)
        predicted = max(labels, key=lambda label: (probabilities[label], -LABEL_MAP[label]))
        return {
            "confidence": probabilities[predicted],
            "label": predicted,
            "model_version": self.model_version,
            "probabilities": probabilities,
            "threshold_version": self.threshold_version,
        }


def evaluate(adapter: ClassifierAdapter, records: list[dict[str, str]], test_ids: list[str]) -> dict[str, object]:
    by_id = {record["id"]: record for record in records}
    predictions = []
    for record_id in test_ids:
        prediction = adapter.predict(by_id[record_id]["text"])
        predictions.append({"case_id": record_id, "predicted": prediction["label"], "true": by_id[record_id]["label"]})
    correct = sum(row["predicted"] == row["true"] for row in predictions)
    return {"accuracy": round(correct / len(predictions), 4), "predictions": predictions}


def run_demo() -> dict[str, object]:
    manifest, model = build_manifest(DATASET, SPLIT_IDS)
    validate_manifest(manifest, DATASET)
    adapter = ClassifierAdapter(model, manifest)
    return {
        "evaluation": evaluate(adapter, DATASET, SPLIT_IDS["test"]),
        "manifest": manifest,
        "sample_prediction": adapter.predict("退款 失败"),
    }


def main() -> None:
    print(json.dumps(run_demo(), ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
