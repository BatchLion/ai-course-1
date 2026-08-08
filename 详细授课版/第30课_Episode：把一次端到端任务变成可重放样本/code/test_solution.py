import math
import unittest

from solution import build_episode, config_fingerprint, replay_episode


def valid_episode(**overrides):
    fields = {
        "case_id": "case-1",
        "task_id": "answer",
        "input_data": {"q": "hello"},
        "result": {"answer": "world"},
        "status": "success",
        "public_config": {"timeout": 10, "nested": {"top_k": 3}},
        "data_version": "data-v1",
        "trace_id": "trace-1",
    }
    fields.update(overrides)
    return build_episode(**fields)


class EpisodeTests(unittest.TestCase):
    def test_success_is_stable_across_dictionary_order(self) -> None:
        left = {"model": "mock", "params": {"top_k": 3, "temperature": 0}}
        right = {"params": {"temperature": 0, "top_k": 3}, "model": "mock"}
        self.assertEqual(config_fingerprint(left), config_fingerprint(right))
        self.assertTrue(replay_episode(valid_episode())["replay_matches"])

    def test_failure_rejects_non_standard_or_secret_config(self) -> None:
        with self.assertRaisesRegex(ValueError, "non_finite_number"):
            config_fingerprint({"temperature": math.nan})
        with self.assertRaisesRegex(ValueError, "secret_key_forbidden"):
            config_fingerprint({"api_key": "sk-test"})

    def test_engineering_invariant_retains_failure_episode(self) -> None:
        episode = valid_episode(
            status="schema_error",
            result={"error_type": "MissingField", "field": "citations"},
        )
        self.assertEqual(episode["status"], "schema_error")
        self.assertEqual(episode["schema_version"], "episode.v1")
        self.assertEqual(replay_episode(episode)["case_id"], "case-1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
