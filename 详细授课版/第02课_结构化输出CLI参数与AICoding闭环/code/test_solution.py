import json
import unittest

from solution import MockModel, parse_reply, render_reply, run_once


class Lesson02Tests(unittest.TestCase):
    def setUp(self):
        self.raw = json.dumps(
            {"answer": "需要订单号", "evidence": ["退款规则第2条"], "confidence_flag": "high"},
            ensure_ascii=False,
        )

    def test_success_renders_both_formats_from_one_object(self):
        model = MockModel(self.raw)
        result = run_once(model)
        self.assertEqual(result["json"]["answer"], "需要订单号")
        self.assertIn("退款规则第2条", result["text"])
        self.assertEqual(model.call_count, 1)

    def test_malformed_json_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "not JSON"):
            parse_reply("{bad")

    def test_unknown_enum_is_rejected(self):
        raw = json.dumps({"answer": "x", "evidence": [], "confidence_flag": "maybe"})
        with self.assertRaisesRegex(ValueError, "confidence"):
            parse_reply(raw)

    def test_renderer_cannot_accept_unknown_format(self):
        reply = parse_reply(self.raw)
        with self.assertRaisesRegex(ValueError, "format"):
            render_reply(reply, "xml")

    def test_model_is_called_once_invariant(self):
        model = MockModel(self.raw)
        run_once(model)
        self.assertEqual(model.call_count, 1)


if __name__ == "__main__":
    unittest.main()
