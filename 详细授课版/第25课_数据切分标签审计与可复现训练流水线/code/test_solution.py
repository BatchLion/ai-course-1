import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution import ClassifierAdapter, DATASET, DEFAULT_MODEL_CONFIG, SPLIT_IDS, build_manifest, evaluate, validate_dataset_and_splits, validate_manifest


HERE = Path(__file__).resolve().parent


class ReproduciblePipelineTests(unittest.TestCase):
    def test_success_manifest_and_classifier_adapter(self) -> None:
        manifest, model = build_manifest(DATASET, SPLIT_IDS)
        validate_manifest(manifest, DATASET)
        prediction = ClassifierAdapter(model, manifest).predict("退款 失败")
        self.assertEqual(set(prediction), {"confidence", "label", "model_version", "probabilities", "threshold_version"})
        self.assertEqual(prediction["label"], "refund")
        self.assertAlmostEqual(sum(prediction["probabilities"].values()), 1.0)
        self.assertEqual(prediction["model_version"], manifest["run_id"])

    def test_test_split_evaluation_is_exact(self) -> None:
        manifest, model = build_manifest(DATASET, SPLIT_IDS)
        result = evaluate(ClassifierAdapter(model, manifest), DATASET, SPLIT_IDS["test"])
        self.assertEqual(result["accuracy"], 1.0)
        self.assertEqual([row["case_id"] for row in result["predictions"]], SPLIT_IDS["test"])

    def test_model_config_mutation_changes_run_id(self) -> None:
        baseline, _ = build_manifest(DATASET, SPLIT_IDS)
        changed = copy.deepcopy(DEFAULT_MODEL_CONFIG)
        changed["alpha"] = 2.0
        mutated, _ = build_manifest(DATASET, SPLIT_IDS, model_config=changed)
        self.assertNotEqual(baseline["run_id"], mutated["run_id"])
        self.assertNotEqual(baseline["model_artifact_sha256"], mutated["model_artifact_sha256"])

    def test_every_dataset_id_is_bound_to_exactly_one_split(self) -> None:
        manifest, _ = build_manifest(DATASET, SPLIT_IDS)
        assigned = [item for split_data in manifest["splits"].values() for item in split_data["ids"]]
        self.assertEqual(set(assigned), {record["id"] for record in DATASET})
        self.assertEqual(len(assigned), len(set(assigned)))
        self.assertTrue(all(manifest["splits"][name]["sha256"] for name in manifest["splits"]))

    def test_split_leakage_and_missing_ids_are_rejected(self) -> None:
        leaked = copy.deepcopy(SPLIT_IDS)
        leaked["test"].append("T1")
        with self.assertRaisesRegex(ValueError, "SPLIT_LEAKAGE"):
            validate_dataset_and_splits(DATASET, leaked)
        missing = copy.deepcopy(SPLIT_IDS)
        missing["test"].remove("E3")
        with self.assertRaisesRegex(ValueError, "SPLIT_COVERAGE_MISMATCH"):
            validate_dataset_and_splits(DATASET, missing)

    def test_manifest_tamper_is_rejected(self) -> None:
        manifest, _ = build_manifest(DATASET, SPLIT_IDS)
        manifest["code_version"] = "untracked"
        with self.assertRaisesRegex(ValueError, "MANIFEST_PROVENANCE_MISMATCH"):
            validate_manifest(manifest, DATASET)

    def test_stdout_matches_expected(self) -> None:
        completed = subprocess.run([sys.executable, "solution.py"], cwd=HERE, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(completed.stdout), json.loads((HERE / "expected_output.json").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
