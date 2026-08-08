"""第27课：LoRA 数学 toy 与可供真实 PEFT 扩展的预计算 manifest。"""

from __future__ import annotations

import copy
import hashlib
import json
import math


TOY_CHECKPOINT = b"toy-lora-adapter-weights-v1"
TOY_DATASET = [
    {"id": "train-1", "label": "refund", "text": "申请退款"},
    {"id": "valid-1", "label": "shipping", "text": "物流延迟"},
]


def canonical_hash(value: object) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def matvec(matrix: list[list[float]], vector: list[float]) -> list[float]:
    if not matrix or any(len(row) != len(vector) for row in matrix):
        raise ValueError("MATRIX_VECTOR_SHAPE_MISMATCH")
    return [sum(value * vector[index] for index, value in enumerate(row)) for row in matrix]


def lora_forward(
    base: list[list[float]],
    a: list[list[float]],
    b: list[list[float]],
    vector: list[float],
    alpha: float,
) -> list[float]:
    rank = len(a)
    if rank <= 0 or any(len(row) != len(vector) for row in a):
        raise ValueError("INVALID_A_SHAPE")
    if len(b) != len(base) or any(len(row) != rank for row in b):
        raise ValueError("INVALID_B_SHAPE")
    if not isinstance(alpha, (int, float)) or isinstance(alpha, bool) or not math.isfinite(float(alpha)) or alpha <= 0:
        raise ValueError("INVALID_ALPHA")
    base_output = matvec(base, vector)
    low_rank = matvec(b, matvec(a, vector))
    scale = alpha / rank
    return [round(base_value + scale * delta, 6) for base_value, delta in zip(base_output, low_rank)]


def parameter_counts(base: list[list[float]], rank: int) -> dict[str, float | int]:
    if not base or not isinstance(rank, int) or isinstance(rank, bool) or rank <= 0:
        raise ValueError("INVALID_PARAMETER_SHAPE")
    output_dim = len(base)
    input_dim = len(base[0])
    if not input_dim or any(len(row) != input_dim for row in base):
        raise ValueError("RAGGED_BASE_MATRIX")
    base_count = output_dim * input_dim
    adapter_count = rank * input_dim + output_dim * rank
    return {"adapter": adapter_count, "adapter_to_base_ratio": round(adapter_count / base_count, 6), "base": base_count}


def validate_config(config: dict[str, object], known_modules: set[str]) -> None:
    required = {
        "alpha", "base_model_id", "base_revision", "dropout", "label_mapping", "peft_version",
        "prompt_template", "rank", "seed", "target_modules", "tokenizer_id", "tokenizer_revision",
        "training_args", "transformers_version",
    }
    if set(config) != required:
        missing = sorted(required - set(config))
        extra = sorted(set(config) - required)
        raise ValueError(f"CONFIG_FIELDS_MISMATCH:missing={missing}:extra={extra}")
    for name in ("rank", "alpha", "dropout"):
        value = config[name]
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(float(value)):
            raise ValueError(f"INVALID_NUMERIC:{name}")
    if int(config["rank"]) <= 0 or float(config["alpha"]) <= 0:
        raise ValueError("RANK_AND_ALPHA_MUST_BE_POSITIVE")
    if not 0 <= float(config["dropout"]) < 1:
        raise ValueError("INVALID_DROPOUT")
    target_modules = config["target_modules"]
    if not isinstance(target_modules, list) or not target_modules or len(target_modules) != len(set(target_modules)):
        raise ValueError("INVALID_TARGET_MODULES")
    unknown = sorted(set(target_modules) - known_modules)
    if unknown:
        raise ValueError(f"TARGET_MODULE_NOT_FOUND:{unknown[0]}")
    label_mapping = config["label_mapping"]
    if not isinstance(label_mapping, dict) or not label_mapping or len(set(label_mapping.values())) != len(label_mapping):
        raise ValueError("INVALID_LABEL_MAPPING")
    required_training_args = {"batch_size", "epochs", "gradient_accumulation_steps", "learning_rate", "max_length", "optimizer"}
    if not isinstance(config["training_args"], dict) or set(config["training_args"]) != required_training_args:
        raise ValueError("TRAINING_ARGS_FIELDS_MISMATCH")


def adapter_manifest(
    config: dict[str, object],
    *,
    dataset_sha256: str,
    split_ids_sha256: str,
    checkpoint: bytes,
) -> dict[str, object]:
    validate_config(config, {"q_proj", "v_proj"})
    if not all(isinstance(value, str) and len(value) == 64 for value in (dataset_sha256, split_ids_sha256)):
        raise ValueError("INVALID_DATA_PROVENANCE_HASH")
    core = {
        "artifact": {
            "checkpoint_sha256": hashlib.sha256(checkpoint).hexdigest(),
            "serialization": "toy_bytes_v1",
        },
        "artifact_type": "toy_lora_adapter",
        "base_model": {"id": config["base_model_id"], "revision": config["base_revision"]},
        "data": {"dataset_sha256": dataset_sha256, "split_ids_sha256": split_ids_sha256},
        "format_version": "peft-manifest-v1",
        "libraries": {"peft": config["peft_version"], "transformers": config["transformers_version"]},
        "lora": {
            "alpha": config["alpha"],
            "bias": "none",
            "dropout": config["dropout"],
            "rank": config["rank"],
            "target_modules": list(config["target_modules"]),
        },
        "task": {"label_mapping": dict(config["label_mapping"]), "prompt_template": config["prompt_template"]},
        "teaching_boundary": "toy_checkpoint_not_a_trained_language_model",
        "tokenizer": {"id": config["tokenizer_id"], "revision": config["tokenizer_revision"]},
        "training": {"args": copy.deepcopy(config["training_args"]), "seed": config["seed"]},
    }
    return {**core, "manifest_id": "adapter_" + canonical_hash(core)[:16]}


def expected_runtime_from_manifest(manifest: dict[str, object]) -> dict[str, object]:
    return {
        "base_model_id": manifest["base_model"]["id"],
        "base_revision": manifest["base_model"]["revision"],
        "label_mapping": copy.deepcopy(manifest["task"]["label_mapping"]),
        "peft_version": manifest["libraries"]["peft"],
        "prompt_template": manifest["task"]["prompt_template"],
        "target_modules": list(manifest["lora"]["target_modules"]),
        "tokenizer_id": manifest["tokenizer"]["id"],
        "tokenizer_revision": manifest["tokenizer"]["revision"],
        "transformers_version": manifest["libraries"]["transformers"],
    }


def validate_manifest_compatibility(manifest: dict[str, object], runtime: dict[str, object]) -> None:
    if manifest.get("format_version") != "peft-manifest-v1" or manifest.get("artifact_type") != "toy_lora_adapter":
        raise ValueError("UNSUPPORTED_MANIFEST_FORMAT")
    expected = expected_runtime_from_manifest(manifest)
    if set(runtime) != set(expected):
        raise ValueError("RUNTIME_FIELDS_MISMATCH")
    error_codes = {
        "base_model_id": "BASE_MODEL_ID_MISMATCH",
        "base_revision": "BASE_REVISION_MISMATCH",
        "label_mapping": "LABEL_MAPPING_MISMATCH",
        "peft_version": "PEFT_VERSION_MISMATCH",
        "prompt_template": "PROMPT_TEMPLATE_MISMATCH",
        "target_modules": "TARGET_MODULES_MISMATCH",
        "tokenizer_id": "TOKENIZER_ID_MISMATCH",
        "tokenizer_revision": "TOKENIZER_REVISION_MISMATCH",
        "transformers_version": "TRANSFORMERS_VERSION_MISMATCH",
    }
    for field in expected:
        if runtime[field] != expected[field]:
            raise ValueError(error_codes[field])


def load_adapter(manifest: dict[str, object], runtime: dict[str, object], checkpoint: bytes) -> dict[str, object]:
    validate_manifest_compatibility(manifest, runtime)
    actual_hash = hashlib.sha256(checkpoint).hexdigest()
    if actual_hash != manifest["artifact"]["checkpoint_sha256"]:
        raise ValueError("CHECKPOINT_SHA256_MISMATCH")
    return {
        "base_model": f"{runtime['base_model_id']}@{runtime['base_revision']}",
        "checkpoint_verified": True,
        "manifest_id": manifest["manifest_id"],
        "target_modules": list(runtime["target_modules"]),
    }


def demo_config() -> dict[str, object]:
    return {
        "alpha": 2,
        "base_model_id": "course/mock-transformer",
        "base_revision": "rev-a1",
        "dropout": 0.05,
        "label_mapping": {"refund": 0, "shipping": 1},
        "peft_version": "0.14.0",
        "prompt_template": "<TICKET>{text}</TICKET><INTENT>",
        "rank": 1,
        "seed": 17,
        "target_modules": ["q_proj", "v_proj"],
        "tokenizer_id": "course/mock-tokenizer",
        "tokenizer_revision": "tok-b2",
        "training_args": {
            "batch_size": 8,
            "epochs": 3,
            "gradient_accumulation_steps": 4,
            "learning_rate": "2e-4",
            "max_length": 256,
            "optimizer": "adamw_torch",
        },
        "transformers_version": "4.48.0",
    }


def run_demo() -> dict[str, object]:
    base = [
        [1, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, 0, 0, 0, 0, 0],
        [0, 0, 1, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 0, 0, 0, 0],
    ]
    a = [[0.1, 0.1, 0, 0, 0, 0, 0, 0]]
    b = [[0.5], [-0.5], [1.0], [0.0]]
    vector = [1, 2, 3, 4, 0, 0, 0, 0]
    before = copy.deepcopy(base)
    split_ids = {"train": ["train-1"], "validation": ["valid-1"]}
    manifest = adapter_manifest(
        demo_config(),
        dataset_sha256=canonical_hash(TOY_DATASET),
        split_ids_sha256=canonical_hash(split_ids),
        checkpoint=TOY_CHECKPOINT,
    )
    loaded = load_adapter(manifest, expected_runtime_from_manifest(manifest), TOY_CHECKPOINT)
    return {
        "base_unchanged": base == before,
        "forward_output": lora_forward(base, a, b, vector, alpha=2),
        "load_result": loaded,
        "manifest": manifest,
        "parameter_counts": parameter_counts(base, rank=1),
    }


def main() -> None:
    print(json.dumps(run_demo(), ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
