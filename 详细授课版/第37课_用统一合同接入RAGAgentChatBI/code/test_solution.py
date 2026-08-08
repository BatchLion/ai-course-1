import json
import unittest

from solution import ErrorCode, ModuleError, ModuleRegistry, build_registry


class ModuleIntegrationTests(unittest.TestCase):
    def test_success_all_modules_return_one_result_contract(self) -> None:
        registry = build_registry()
        for name in ("rag", "agent", "chatbi"):
            result = registry.invoke(name, {}, trace_id=f"t-{name}")
            self.assertEqual(result.status, "success")
            self.assertIsInstance(result.data, dict)
            self.assertIsInstance(result.citations, list)
            self.assertEqual(result.trace_id, f"t-{name}")

    def test_generic_failure_is_isolated_and_low_sensitive(self) -> None:
        registry = build_registry()
        failure = registry.invoke("chatbi", {"force_error": True}, trace_id="t-fail")
        healthy = registry.invoke("rag", {}, trace_id="t-ok")
        self.assertEqual(failure.error_code, ErrorCode.MODULE_FAILED)
        self.assertEqual(healthy.status, "success")
        self.assertNotIn("private connection", json.dumps(failure.to_dict()))

    def test_illegal_module_error_code_is_never_returned(self) -> None:
        registry = ModuleRegistry()

        def bad(payload):
            raise ModuleError("TEST_SECRET_DO_NOT_USE")

        registry.register("bad", bad)
        result = registry.invoke("bad", {}, trace_id="t-bad")
        self.assertEqual(result.error_code, ErrorCode.MODULE_FAILED)
        self.assertNotIn("TEST_SECRET_DO_NOT_USE", json.dumps(result.to_dict()))

    def test_duplicate_and_unknown_modules_follow_contract(self) -> None:
        registry = ModuleRegistry()
        registry.register("x", lambda payload: ({}, []))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            registry.register("x", lambda payload: ({}, []))
        unknown = registry.invoke("missing", {}, trace_id="t-missing")
        self.assertEqual(unknown.error_code, ErrorCode.UNKNOWN_MODULE)
        self.assertEqual(unknown.trace_id, "t-missing")


if __name__ == "__main__":
    unittest.main(verbosity=2)
