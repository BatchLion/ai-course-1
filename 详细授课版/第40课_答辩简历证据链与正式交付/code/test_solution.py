import unittest

from solution import fallback_command, run_demo


class DemoLadderTests(unittest.TestCase):
    def test_success_mock_explicitly_discloses_mode_and_evidence(self) -> None:
        result = run_demo(case_id="faq-07", provider="mock", timeout=10, simulate="success")
        self.assertEqual(result["status"], "MOCK_SUCCESS")
        self.assertTrue(result["mode_disclosed"])
        self.assertEqual(result["evidence_ref"], "episodes/faq-07.json")

    def test_failure_timeout_is_nonzero_and_preserves_same_case(self) -> None:
        result = run_demo(case_id="faq-07", provider="real", timeout=10, simulate="timeout")
        self.assertEqual(result["status"], "LIVE_TIMEOUT")
        self.assertEqual(result["exit_code"], 2)
        self.assertIn("--case faq-07", result["fallback"])
        self.assertIn("--provider mock", result["fallback"])
        self.assertIn("--timeout 10", result["fallback"])

    def test_engineering_invariant_rejects_bad_timeout_and_does_not_mask_failure(self) -> None:
        with self.assertRaisesRegex(ValueError, "timeout_must"):
            fallback_command("faq-07", 0)
        failed = run_demo(case_id="faq-07", provider="real", timeout=10, simulate="failure")
        self.assertEqual(failed["status"], "LIVE_FAILED")
        self.assertNotEqual(failed["exit_code"], 0)
        self.assertNotIn("SUCCESS", failed["status"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
