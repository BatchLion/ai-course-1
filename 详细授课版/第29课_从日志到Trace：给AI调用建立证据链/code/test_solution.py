import json
import unittest

from solution import input_summary, run_chain


class TraceHarnessTests(unittest.TestCase):
    def test_success_closes_every_span(self) -> None:
        run = run_chain()
        starts = {e["span_id"] for e in run["events"] if e["event"] == "start"}
        ends = {e["span_id"] for e in run["events"] if e["event"] == "end"}
        self.assertEqual(starts, ends)
        self.assertTrue(all(e.get("status") == "success" for e in run["events"] if e["event"] == "end"))

    def test_timeout_closes_root_and_preserves_error_type(self) -> None:
        run = run_chain(fail_retriever=True)
        end_events = [e for e in run["events"] if e["event"] == "end"]
        self.assertEqual(run["result"], "fallback_required")
        self.assertEqual(end_events[-1]["name"], "request")
        self.assertEqual(end_events[-1]["error_type"], "TimeoutError")

    def test_engineering_invariants_keep_one_trace_and_no_secret(self) -> None:
        run = run_chain(fail_retriever=True)
        serialized = json.dumps(run, ensure_ascii=False)
        self.assertEqual(len({e["trace_id"] for e in run["events"]}), 1)
        self.assertNotIn("sk-test-DO-NOT-LOG", serialized)
        self.assertNotIn("api_key", serialized)
        self.assertNotIn("text", input_summary("secret text"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
