from dataclasses import replace
import sys
import unittest

from solution import GateSpec, local_gate_specs, package_release, run_gate, run_release


class ReleaseGateTests(unittest.TestCase):
    def test_real_local_runner_reports_success_failure_and_timeout(self) -> None:
        success_spec = GateSpec("tests", (sys.executable, "-c", "raise SystemExit(0)"), 1)
        success = run_gate(success_spec)
        failure = run_gate(GateSpec("tests", (sys.executable, "-c", "raise SystemExit(3)"), 1))
        timeout = run_gate(GateSpec("tests", (sys.executable, "-c", "import time; time.sleep(0.2)"), 0.02))
        unavailable = run_gate(replace(success_spec, command=("missing-local-gate-program",)))
        self.assertEqual((success.status, failure.status, timeout.status), ("passed", "failed", "timeout"))
        self.assertEqual(timeout.exit_code, 124)
        self.assertEqual((unavailable.status, unavailable.exit_code), ("unavailable", 127))

    def test_missing_required_gate_blocks_without_calling_builder(self) -> None:
        calls = []
        specs = [spec for spec in local_gate_specs() if spec.name != "links"]
        result = run_release(specs, lambda: calls.append("called") or {"ok": True})
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("missing:links", result["failed_gates"])
        self.assertEqual(calls, [])

    def test_all_required_gates_package_bound_manifest(self) -> None:
        result = run_release(
            local_gate_specs(),
            lambda: package_release("v1.0.0-rc1", "v1.0.0-rc1", {"README.md": b"run"}),
        )
        self.assertEqual(result["status"], "RELEASED")
        self.assertTrue(result["manifest_bound"])

    def test_unsafe_secret_or_tag_mismatch_never_packages(self) -> None:
        self.assertEqual(package_release("v1.0.0-rc1", "v1.0.0-rc1", {"../secret.env": b"x"})["error_code"], "UNSAFE_PACKAGE_PATH")
        self.assertEqual(package_release("v1.0.0-rc1", "v1.0.0-rc1", {"app.txt": b"token=TEST_SECRET"})["error_code"], "SECRET_DETECTED")
        self.assertEqual(package_release("v1.0.0-rc1", "v1.0.0-rc2", {"README.md": b"x"})["error_code"], "TAG_VERSION_MISMATCH")


if __name__ == "__main__":
    unittest.main(verbosity=2)
