"""第27课：纯标准库 LoRA 低秩前向与可复现 adapter manifest（教学 toy）。"""

from __future__ import annotations

import copy
import hashlib
import json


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
    base_output = matvec(base, vector)
    low_rank = matvec(b, matvec(a, vector))
    scale = alpha / rank
    return [round(base_value + scale * delta, 6) for base_value, delta in zip(base_output, low_rank)]


def parameter_counts(base: list[list[float]], rank: int) -> dict[str, float | int]:
    if not base or rank <= 0:
        raise ValueError("INVALID_PARAMETER_SHAPE")
    output_dim = len(base)
    input_dim = len(base[0])
    if any(len(row) != input_dim for row in base):
        raise ValueError("RAGGED_BASE_MATRIX")
    base_count = output_dim * input_dim
    adapter_count = rank * input_dim + output_dim * rank
    return {
        "adapter": adapter_count,
        "adapter_to_base_ratio": round(adapter_count / base_count, 6),
        "base": base_count,
    }


def validate_config(config: dict[str, object], known_modules: set[str]) -> None:
    required = {"alpha", "base_model_id", "base_revision", "dropout", "rank", "target_modules"}
    missing = sorted(required - set(config))
    if missing:
        raise ValueError(f"MISSING_CONFIG:{missing[0]}")
    if int(config["rank"]) <= 0 or float(config["alpha"]) <= 0:
        raise ValueError("RANK_AND_ALPHA_MUST_BE_POSITIVE")
    if not 0 <= float(config["dropout"]) < 1:
        raise ValueError("INVALID_DROPOUT")
    unknown = sorted(set(config["target_modules"]) - known_modules)
    if unknown:
        raise ValueError(f"TARGET_MODULE_NOT_FOUND:{unknown[0]}")


def adapter_manifest(config: dict[str, object], dataset_hash: str) -> dict[str, object]:
    validate_config(config, {"q_proj", "v_proj"})
    core = {
        "base_model_id": config["base_model_id"],
        "base_revision": config["base_revision"],
        "dataset_hash": dataset_hash,
        "lora": {
            "alpha": config["alpha"],
            "dropout": config["dropout"],
            "rank": config["rank"],
            "target_modules": config["target_modules"],
        },
        "prompt_template": config["prompt_template"],
        "seed": config["seed"],
    }
    manifest_id = "adapter_" + hashlib.sha256(json.dumps(core, sort_keys=True).encode()).hexdigest()[:10]
    return {**core, "manifest_id": manifest_id}


def main() -> None:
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
    config = {
        "alpha": 2,
        "base_model_id": "course/mock-transformer",
        "base_revision": "rev-a1",
        "dropout": 0.05,
        "prompt_template": "<TICKET>{text}</TICKET><INTENT>",
        "rank": 1,
        "seed": 17,
        "target_modules": ["q_proj", "v_proj"],
    }
    output = {
        "base_unchanged": base == before,
        "forward_output": lora_forward(base, a, b, vector, alpha=2),
        "manifest": adapter_manifest(config, "tickets-sha256-8f3a"),
        "parameter_counts": parameter_counts(base, rank=1),
        "teaching_boundary": "toy_matrix_not_a_trained_language_model",
    }
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
