import json
import unittest

from solution import build_request_trace, jsonl_lines, make_event, safe


class Lesson04Tests(unittest.TestCase):
    def test_recursive_redaction_and_raw_text_omission(self):
        value = {
            "Email": "a@b.com",
            "items": [{"api_key": "secret", "prompt": "raw customer text"}],
            "ok": "visible",
        }
        cleaned = safe(value)
        self.assertEqual(cleaned["Email"], "***")
        self.assertEqual(cleaned["items"][0]["api_key"], "***")
        self.assertEqual(cleaned["items"][0]["prompt"], "[omitted]")
        self.assertEqual(cleaned["ok"], "visible")

    def test_missing_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "trace_id"):
            make_event("t", "x", "", "span", None, "ok", 1, {})

    def test_invalid_status_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "status"):
            make_event("t", "x", "trace", "span", None, "success", 1, {})

    def test_four_span_trace_has_valid_parentage(self):
        events = build_request_trace(["raw model output must not be logged"])
        self.assertEqual(len(events), 4)
        self.assertEqual({event["trace_id"] for event in events}, {"trace-001"})
        self.assertEqual(len({event["span_id"] for event in events}), 4)
        self.assertIsNone(events[0]["parent_span_id"])
        self.assertTrue(all(event["parent_span_id"] == "span-request" for event in events[1:]))
        self.assertEqual([event["event"] for event in events], [
            "request.received",
            "llm.completed",
            "parser.validate",
            "response.sent",
        ])

    def test_each_jsonl_line_parses_and_contains_no_raw_values(self):
        lines = jsonl_lines(build_request_trace(["raw model output must not be logged"]))
        parsed = [json.loads(line) for line in lines]
        self.assertEqual(len(parsed), 4)
        serialized = "\n".join(lines)
        for forbidden in (
            "raw model output",
            "13800000000",
            "sk-demo",
            "不得进入日志的原始Prompt",
            "原始错误详情",
        ):
            self.assertNotIn(forbidden, serialized)
        self.assertEqual(parsed[2]["attributes"]["schema_error_count"], 1)
        self.assertEqual(parsed[3]["attributes"]["http_status"], 502)


if __name__ == "__main__":
    unittest.main()
