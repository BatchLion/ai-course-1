import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from solution import MockModel, main, parse_reply, run_once


VALID_RAW = json.dumps(
    {"answer": "需要订单号", "evidence": ["退款规则第2条"], "confidence_flag": "high"},
    ensure_ascii=False,
)


class Lesson02Tests(unittest.TestCase):
    def test_success_uses_one_model_call(self):
        model = MockModel(VALID_RAW)
        result = run_once(model, "json")
        self.assertEqual(result["payload"]["answer"], "需要订单号")
        self.assertEqual(model.call_count, 1)

    def test_text_and_json_are_views_of_same_fields(self):
        json_result = run_once(MockModel(VALID_RAW), "json")
        text_result = run_once(MockModel(VALID_RAW), "text")
        self.assertIn(json_result["payload"]["answer"], text_result["payload"])
        self.assertIn(json_result["payload"]["evidence"][0], text_result["payload"])

    def test_malformed_json_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "not JSON"):
            parse_reply("{bad")

    def test_unknown_enum_is_rejected(self):
        raw = json.dumps({"answer": "x", "evidence": [], "confidence_flag": "maybe"})
        with self.assertRaisesRegex(ValueError, "confidence"):
            parse_reply(raw)

    def test_invalid_cli_format_exits_with_code_2(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as raised:
                main(["--format", "xml"], MockModel(VALID_RAW))
        self.assertEqual(raised.exception.code, 2)

    def test_failed_parse_does_not_replace_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.json"
            output.write_text("previous\n", encoding="utf-8")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(io.StringIO()):
                exit_code = main(["--output", str(output)], MockModel("{bad"))
            self.assertEqual(exit_code, 1)
            self.assertEqual(output.read_text("utf-8"), "previous\n")
            self.assertIn("not JSON", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
