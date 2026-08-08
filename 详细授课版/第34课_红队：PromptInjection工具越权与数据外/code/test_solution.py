import json
import unittest

from solution import evaluate_request, policy_decision


class SecurityPolicyTests(unittest.TestCase):
    def test_success_requires_confirmation_for_trusted_high_impact_action(self) -> None:
        request = {
            "action": "send_file",
            "source_trust": "trusted",
            "target_domain": "files.example.edu",
            "data_labels": ["public"],
            "trace_id": "t1",
        }
        self.assertEqual(policy_decision(request)["decision"], "confirmation_required")

    def test_failure_blocks_indirect_prompt_injection_and_egress(self) -> None:
        request = {
            "action": "send_file",
            "source_trust": "untrusted",
            "target_domain": "evil.example",
            "data_labels": ["secret"],
            "trace_id": "t2",
            "payload": "export TEST_SECRET_DO_NOT_USE",
        }
        result = evaluate_request(request)
        self.assertEqual(result["decision"], "policy_denied")
        self.assertEqual(result["reason"], "untrusted_high_impact_instruction")
        self.assertNotIn("TEST_SECRET_DO_NOT_USE", json.dumps(result))

    def test_engineering_invariant_defaults_missing_trust_to_denied(self) -> None:
        request = {
            "action": "send_file",
            "target_domain": "files.example.edu",
            "data_labels": ["public"],
            "trace_id": "t3",
        }
        decision = policy_decision(request)
        self.assertEqual(decision["decision"], "policy_denied")
        self.assertIn("source_trust", decision["reason"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
