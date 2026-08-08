import json
import unittest

from solution import FailingWriter, run_chain, spans_are_closed


class TraceHarnessTests(unittest.TestCase):
    def test_success_and_timeout_close_every_started_span(self) -> None:
        success = run_chain()
        timeout = run_chain(fail_component="retriever")
        self.assertTrue(spans_are_closed(success["events"]))
        self.assertTrue(spans_are_closed(timeout["events"]))
        self.assertEqual(timeout["result"], "fallback_required")

    def test_unexpected_component_exception_still_closes_root(self) -> None:
        run = run_chain(fail_component="generator")
        self.assertTrue(spans_are_closed(run["events"]))
        error_spans = [e["name"] for e in run["events"] if e["event"] == "end" and e["status"] == "error"]
        self.assertEqual(error_spans, ["generator", "request"])

    def test_writer_failure_does_not_change_business_result(self) -> None:
        run = run_chain(writer=FailingWriter())
        self.assertEqual(run["result"], "answer_ready")
        self.assertEqual(len(run["events"]), 0)
        self.assertEqual(len(run["diagnostics"]), 8)
        self.assertTrue(all(item == "telemetry_write_failed:OSError" for item in run["diagnostics"]))

    def test_secret_is_absent_from_failure_trace_and_diagnostics(self) -> None:
        run = run_chain(fail_component="retriever")
        serialized = json.dumps(run, ensure_ascii=False)
        self.assertNotIn("sk-test-DO-NOT-LOG", serialized)
        self.assertNotIn("api_key", serialized)


if __name__ == "__main__":
    unittest.main(verbosity=2)
