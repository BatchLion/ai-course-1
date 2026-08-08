import json
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from solution import fallback_command, run_demo


class DemoLadderTests(unittest.TestCase):
    def test_success_runs_real_local_mock_provider_and_discloses_evidence(self) -> None:
        result = run_demo(case_id="faq-07", provider="mock", timeout=1.0, simulate="success")
        self.assertEqual(result["status"], "MOCK_SUCCESS")
        self.assertTrue(result["mode_disclosed"])
        self.assertEqual(result["evidence_ref"], "episodes/faq-07.json")

    def test_failure_actual_timeout_is_bounded_and_keeps_same_case(self) -> None:
        started = time.monotonic()
        result = run_demo(case_id="faq-07", provider="real", timeout=0.1, simulate="timeout")
        elapsed = time.monotonic() - started
        self.assertEqual(result["status"], "LIVE_TIMEOUT")
        self.assertEqual(result["exit_code"], 2)
        self.assertLess(elapsed, 1.0)
        command = result["fallback_command"]
        self.assertEqual(command[command.index("--case") + 1], "faq-07")
        self.assertEqual(command[command.index("--timeout") + 1], "0.1")

    def test_failure_provider_exit_is_not_masked_as_success(self) -> None:
        result = run_demo(case_id="faq-07", provider="real", timeout=1.0, simulate="failure")
        self.assertEqual(result["status"], "LIVE_FAILED")
        self.assertEqual(result["error_code"], "PROVIDER_FAILED")
        self.assertEqual(result["exit_code"], 3)
        self.assertNotIn("SUCCESS", result["status"])

    def test_engineering_invariant_fallback_works_from_different_cwd(self) -> None:
        command = fallback_command("faq-07", 1.0)
        self.assertTrue(Path(command[1]).is_absolute())
        self.assertTrue(Path(command[1]).is_file())
        with tempfile.TemporaryDirectory() as other_cwd:
            completed = subprocess.run(
                command,
                capture_output=True,
                check=False,
                cwd=other_cwd,
                text=True,
                timeout=3,
            )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["status"], "MOCK_SUCCESS")
        self.assertEqual(payload["case_id"], "faq-07")


if __name__ == "__main__":
    unittest.main(verbosity=2)
