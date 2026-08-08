import unittest

from solution import GateResult, package_release, run_release


class ReleaseGateTests(unittest.TestCase):
    def test_success_packages_only_after_every_gate_passes(self) -> None:
        result = run_release(
            [GateResult("tests", "passed"), GateResult("security", "passed")],
            lambda: package_release("v1.0.0-rc1", {"README.md": b"run"}),
        )
        self.assertEqual(result["status"], "RELEASED")
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(result["manifest_entries"], 1)

    def test_failure_or_timeout_never_invokes_packager(self) -> None:
        calls = []

        def builder():
            calls.append("called")
            return {"ok": True}

        for status in ("failed", "timeout"):
            result = run_release([GateResult("quality", status)], builder)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertNotEqual(result["exit_code"], 0)
            self.assertFalse(result["packaged"])
        self.assertEqual(calls, [])

    def test_engineering_invariant_propagates_packaging_failure(self) -> None:
        result = run_release(
            [GateResult("all", "passed")],
            lambda: {"ok": False, "error_code": "MANIFEST_MISMATCH"},
        )
        self.assertEqual(result["exit_code"], 2)
        self.assertIsNone(result["artifact"])
        self.assertEqual(result["failed_gates"], ["MANIFEST_MISMATCH"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
