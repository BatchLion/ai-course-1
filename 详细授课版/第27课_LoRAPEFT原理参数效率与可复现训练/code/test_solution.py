import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import TOY_CHECKPOINT, adapter_manifest, canonical_hash, demo_config, expected_runtime_from_manifest, load_adapter, lora_forward, parameter_counts, validate_config, validate_manifest_compatibility


HERE = Path(__file__).resolve().parent


def make_manifest():
    return adapter_manifest(
        demo_config(),
        dataset_sha256=canonical_hash([{"id": "x"}]),
        split_ids_sha256=canonical_hash({"train": ["x"]}),
        checkpoint=TOY_CHECKPOINT,
    )


class LoraManifestTests(unittest.TestCase):
    def test_success_low_rank_forward_and_verified_load(self) -> None:
        base = [[1, 0], [0, 1]]
        self.assertEqual(lora_forward(base, [[0.5, 0.5]], [[1], [-1]], [2, 0], alpha=1), [3.0, -1.0])
        manifest = make_manifest()
        loaded = load_adapter(manifest, expected_runtime_from_manifest(manifest), TOY_CHECKPOINT)
        self.assertTrue(loaded["checkpoint_verified"])
        self.assertEqual(loaded["manifest_id"], manifest["manifest_id"])

    def test_failure_rejects_unknown_target_module(self) -> None:
        config = demo_config()
        config["target_modules"] = ["bad"]
        with self.assertRaisesRegex(ValueError, "TARGET_MODULE_NOT_FOUND"):
            validate_config(config, {"q_proj", "v_proj"})

    def test_invariant_base_weights_remain_frozen_and_counts_hold(self) -> None:
        base = [[1, 0], [0, 1]]
        before = copy.deepcopy(base)
        lora_forward(base, [[0.5, 0.5]], [[1], [-1]], [2, 0], alpha=1)
        self.assertEqual(base, before)
        self.assertEqual(parameter_counts([[1, 0, 0], [0, 1, 0]], rank=1), {"adapter": 5, "adapter_to_base_ratio": 0.833333, "base": 6})

    def test_manifest_contains_real_peft_extension_fields(self) -> None:
        manifest = make_manifest()
        self.assertEqual(
            set(manifest),
            {"artifact", "artifact_type", "base_model", "data", "format_version", "libraries", "lora", "manifest_id", "task", "teaching_boundary", "tokenizer", "training"},
        )
        self.assertEqual(set(manifest["training"]["args"]), {"batch_size", "epochs", "gradient_accumulation_steps", "learning_rate", "max_length", "optimizer"})
        self.assertEqual(len(manifest["artifact"]["checkpoint_sha256"]), 64)

    def test_loading_rejects_every_material_runtime_mismatch(self) -> None:
        manifest = make_manifest()
        cases = {
            "base_model_id": "BASE_MODEL_ID_MISMATCH",
            "base_revision": "BASE_REVISION_MISMATCH",
            "tokenizer_id": "TOKENIZER_ID_MISMATCH",
            "tokenizer_revision": "TOKENIZER_REVISION_MISMATCH",
            "peft_version": "PEFT_VERSION_MISMATCH",
            "transformers_version": "TRANSFORMERS_VERSION_MISMATCH",
            "label_mapping": "LABEL_MAPPING_MISMATCH",
            "prompt_template": "PROMPT_TEMPLATE_MISMATCH",
            "target_modules": "TARGET_MODULES_MISMATCH",
        }
        for field, error in cases.items():
            runtime = expected_runtime_from_manifest(manifest)
            runtime[field] = {"changed": 1} if isinstance(runtime[field], dict) else ["changed"] if isinstance(runtime[field], list) else "changed"
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, error):
                validate_manifest_compatibility(manifest, runtime)

    def test_loading_rejects_tampered_checkpoint(self) -> None:
        manifest = make_manifest()
        with self.assertRaisesRegex(ValueError, "CHECKPOINT_SHA256_MISMATCH"):
            load_adapter(manifest, expected_runtime_from_manifest(manifest), b"tampered")

    def test_failure_rejects_shape_mismatch(self) -> None:
        with self.assertRaisesRegex(ValueError, "INVALID_B_SHAPE"):
            lora_forward([[1, 0]], [[1, 0]], [[1, 2]], [1, 1], alpha=1)

    def test_stdout_matches_expected(self) -> None:
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
