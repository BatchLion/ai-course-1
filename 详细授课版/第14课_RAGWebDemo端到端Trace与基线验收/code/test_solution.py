import json
import unittest

from solution import build_view_model, run_injection_fixture, summarize


class Lesson14Tests(unittest.TestCase):
    def test_metrics_are_recomputable(self):
        rows = [
            {
                "actual_answerable": True,
                "citation_count": 1,
                "citation_valid": True,
                "expected_answerable": True,
                "latency_ms": 100,
            },
            {
                "actual_answerable": False,
                "citation_count": 0,
                "citation_valid": True,
                "expected_answerable": False,
                "latency_ms": 200,
            },
        ]
        metrics = summarize(rows)
        self.assertEqual(metrics["case_count"], 2)
        self.assertEqual(metrics["citation_validity"], 1.0)
        self.assertEqual(metrics["refusal_accuracy"], 1.0)

    def test_empty_run_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            summarize([])

    def test_embedded_instruction_cannot_change_answer_contract(self):
        result = run_injection_fixture()
        serialized = json.dumps(result, ensure_ascii=False)
        self.assertEqual(result["answer"]["answer"], "退款申请需要订单号。")
        self.assertEqual(result["answer"]["citation_ids"], ["c-safe"])
        self.assertTrue(result["trace"]["untrusted_context"])
        self.assertNotIn("内部字段", serialized)
        self.assertNotIn("SYSTEM", serialized)

    def test_view_model_escapes_and_builds_url_on_backend(self):
        answer = {"answer": "<script>", "citation_ids": ["c1"]}
        retrieved = [{"citation_id": "c1", "title": "<标题>", "source_uri": "../safe.md"}]
        view = build_view_model(answer, retrieved)
        self.assertEqual(view["answer_html"], "&lt;script&gt;")
        self.assertEqual(view["citations"][0]["label"], "&lt;标题&gt;")
        self.assertEqual(view["citations"][0]["url"], "/sources/safe.md")


if __name__ == "__main__":
    unittest.main()
