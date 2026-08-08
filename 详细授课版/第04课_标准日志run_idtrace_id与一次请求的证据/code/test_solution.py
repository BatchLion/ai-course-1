import json
import unittest

from solution import build_validation_trace, make_event, safe


class Lesson04Tests(unittest.TestCase):
    def test_recursive_redaction(self):
        value = {"Email": "a@b.com", "items": [{"api_key": "secret"}], "ok": "visible"}
        self.assertEqual(safe(value), {"Email": "***", "items": [{"api_key": "***"}], "ok": "visible"})

    def test_missing_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "trace_id"):
            make_event("x", "", "span", None, "ok", 1, {})

    def test_invalid_status_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "status"):
            make_event("x", "trace", "span", None, "success", 1, {})

    def test_trace_invariants_and_no_raw_errors(self):
        events = build_validation_trace(["raw model output must not be logged"])
        self.assertEqual({event["trace_id"] for event in events}, {"trace-001"})
        self.assertEqual(len({event["span_id"] for event in events}), len(events))
        self.assertEqual(events[1]["parent_span_id"], events[0]["span_id"])
        serialized = json.dumps(events, ensure_ascii=False)
        self.assertNotIn("raw model output", serialized)
        self.assertNotIn("13800000000", serialized)
        self.assertEqual(events[1]["attributes"]["schema_error_count"], 1)


if __name__ == "__main__":
    unittest.main()
