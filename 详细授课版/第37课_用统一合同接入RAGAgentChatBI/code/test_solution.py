import json
import unittest

from solution import ModuleRegistry, build_registry


class ModuleIntegrationTests(unittest.TestCase):
    def test_success_all_modules_return_one_result_contract(self) -> None:
        registry = build_registry()
        for name in ("rag", "agent", "chatbi"):
            result = registry.invoke(name, {}, trace_id=f"t-{name}")
            self.assertEqual(result.status, "success")
            self.assertIsInstance(result.data, dict)
            self.assertIsInstance(result.citations, list)
            self.assertEqual(result.trace_id, f"t-{name}")

    def test_failure_isolated_and_does_not_leak_connection_string(self) -> None:
        registry = build_registry()
        failure = registry.invoke("chatbi", {"force_error": True}, trace_id="t-fail")
        healthy = registry.invoke("rag", {}, trace_id="t-ok")
        payload = json.dumps(failure.to_dict())
        self.assertEqual(failure.error_code, "MODULE_FAILED")
        self.assertEqual(healthy.status, "success")
        self.assertNotIn("TEST_SECRET_DO_NOT_USE", payload)
        self.assertNotIn("/workspace", payload)

    def test_engineering_invariant_rejects_duplicate_and_unknown_modules(self) -> None:
        registry = ModuleRegistry()
        registry.register("x", lambda payload: ({}, []))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            registry.register("x", lambda payload: ({}, []))
        unknown = registry.invoke("missing", {}, trace_id="t-missing")
        self.assertEqual(unknown.error_code, "UNKNOWN_MODULE")
        self.assertEqual(unknown.trace_id, "t-missing")


if __name__ == "__main__":
    unittest.main(verbosity=2)
