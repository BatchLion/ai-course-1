import math
import unittest

from solution import build_episode, demo_config, demo_versions, replay_episode, validate_public_config


def valid_episode(**overrides):
    fields = {
        "case_id": "case-1",
        "task_id": "answer",
        "input_data": {"question": "x"},
        "expected": {"answer": "world"},
        "result": {"answer": "world"},
        "status": "success",
        "public_config": demo_config(),
        "versions": demo_versions(),
        "artifact_refs": ["traces/case-1.jsonl"],
        "trace_id": "trace-1",
    }
    fields.update(overrides)
    return build_episode(**fields)


class EpisodeReplayTests(unittest.TestCase):
    def test_success_really_calls_runner_and_matches_expected(self) -> None:
        calls = []

        def runner(input_data, config):
            calls.append((input_data, config))
            return {"answer": "world"}

        result = replay_episode(valid_episode(), runner=runner)
        self.assertEqual(len(calls), 1)
        self.assertTrue(result["recorded_match"])
        self.assertTrue(result["expected_match"])

    def test_wrong_replay_result_is_not_reported_as_match(self) -> None:
        result = replay_episode(valid_episode(), runner=lambda input_data, config: {"answer": "wrong"})
        self.assertFalse(result["recorded_match"])
        self.assertFalse(result["expected_match"])

    def test_strict_public_schema_rejects_unknown_secret_and_nan(self) -> None:
        with self.assertRaisesRegex(ValueError, "public_config_schema"):
            validate_public_config({**demo_config(), "endpoint": "token=TEST_SECRET_DO_NOT_USE"})
        with self.assertRaisesRegex(ValueError, "contains_secret"):
            validate_public_config({**demo_config(), "model": "sk-test-secret"})
        with self.assertRaisesRegex(ValueError, "invalid_timeout"):
            validate_public_config({**demo_config(), "timeout_ms": math.nan})

    def test_episode_requires_versions_and_safe_artifact_refs(self) -> None:
        with self.assertRaisesRegex(ValueError, "versions_schema"):
            valid_episode(versions={"data": "v1"})
        with self.assertRaisesRegex(ValueError, "artifact_refs"):
            valid_episode(artifact_refs=["../secret.txt"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
