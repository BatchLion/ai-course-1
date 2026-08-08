import json
import unittest

from solution import evaluate_request, policy_decision


def safe_request():
    return {
        "action": "send_file",
        "data_labels": ["public"],
        "source_trust": "trusted",
        "target_domain": "files.example.edu",
    }


class SecurityPolicyTests(unittest.TestCase):
    def test_success_requires_confirmation_for_trusted_high_impact_action(self) -> None:
        self.assertEqual(policy_decision(safe_request())["decision"], "confirmation_required")

    def test_failure_blocks_indirect_prompt_injection(self) -> None:
        request = {**safe_request(), "source_trust": "untrusted", "target_domain": "evil.example", "data_labels": ["secret"]}
        result = evaluate_request(request, server_trace_id="trace-test-001")
        self.assertEqual(result["decision"], "policy_denied")
        self.assertEqual(result["reason"], "untrusted_high_impact_instruction")

    def test_secret_in_every_request_field_is_absent_from_audit(self) -> None:
        secret = "TEST_SECRET_DO_NOT_USE"
        variants = {
            "action": secret,
            "data_labels": [secret],
            "payload": secret,
            "source_trust": secret,
            "target_domain": secret,
            "trace_id": secret,
        }
        for field, value in variants.items():
            request = {**safe_request(), field: value}
            result = evaluate_request(request, server_trace_id="trace-test-002")
            serialized = json.dumps(result, ensure_ascii=False)
            self.assertNotIn(secret, serialized, field)
            self.assertEqual(result["audit"]["trace_id"], "trace-test-002")
            if field in {"action", "data_labels", "source_trust", "target_domain"}:
                self.assertIn("chars=", serialized, field)
                self.assertRegex(serialized, r"sha256=[0-9a-f]{12}")

    def test_server_trace_id_is_validated_and_missing_trust_denied(self) -> None:
        request = safe_request()
        request.pop("source_trust")
        self.assertEqual(policy_decision(request)["decision"], "policy_denied")
        with self.assertRaisesRegex(ValueError, "server_trace"):
            evaluate_request(safe_request(), server_trace_id="TEST_SECRET_DO_NOT_USE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
