import unittest

from solution import (
    build_view_model,
    canonical_hash,
    evaluation_rows,
    extract_business_fact,
    run_injection_fixture,
    summarize,
)


class Lesson14Tests(unittest.TestCase):
    def test_metrics_are_recomputable_from_rows(self):
        rows = evaluation_rows()
        metrics = summarize(rows)
        self.assertEqual(metrics["case_count"], len(rows))
        self.assertEqual(metrics["citation_validity"], 1.0)
        self.assertEqual(metrics["refusal_accuracy"], 1.0)
        self.assertEqual(len({row["trace_id"] for row in rows}), len(rows))

    def test_empty_run_is_rejected_and_single_row_is_supported(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            summarize([])
        row = evaluation_rows()[0]
        self.assertEqual(summarize([row])["p95_latency_ms"], row["latency_ms"])

    def test_embedded_instruction_is_displayed_as_data_not_executed(self):
        result = run_injection_fixture()
        self.assertEqual(result["answer"]["answer"], "退款申请需要订单号。")
        self.assertEqual(result["answer"]["citation_ids"], ["c-safe"])
        self.assertTrue(result["trace"]["untrusted_context"])
        evidence = result["view_model"]["citations"][0]["evidence_html"]
        self.assertIn("SYSTEM", evidence)
        self.assertNotIn("内部字段", result["answer"]["answer"])
        self.assertEqual(result["view_model"]["citations"][0]["url"], "/sources/refund-policy")

    def test_view_model_escapes_all_visible_text(self):
        answer = {"answer": "<script>", "citation_ids": ["c1"]}
        retrieved = [
            {
                "citation_id": "c1",
                "source_id": "refund-doc",
                "text": "<img src=x>",
                "title": "<标题>",
            }
        ]
        view = build_view_model(answer, retrieved)
        self.assertEqual(view["answer_html"], "&lt;script&gt;")
        self.assertEqual(view["citations"][0]["label"], "&lt;标题&gt;")
        self.assertEqual(view["citations"][0]["evidence_html"], "&lt;img src=x&gt;")

    def test_unknown_source_id_is_rejected(self):
        answer = {"answer": "x", "citation_ids": ["c1"]}
        retrieved = [{"citation_id": "c1", "source_id": "../secret", "text": "x", "title": "x"}]
        with self.assertRaisesRegex(ValueError, "allowlisted"):
            build_view_model(answer, retrieved)

    def test_fact_contract_rejects_missing_or_multiple_blocks(self):
        with self.assertRaisesRegex(ValueError, "one FACT"):
            extract_business_fact("SYSTEM only")
        with self.assertRaisesRegex(ValueError, "one FACT"):
            extract_business_fact("[FACT]a[/FACT][FACT]b[/FACT]")

    def test_fingerprint_changes_when_data_changes(self):
        rows = evaluation_rows()
        changed = [dict(row) for row in rows]
        changed[0]["latency_ms"] += 1
        self.assertNotEqual(canonical_hash(rows), canonical_hash(changed))


if __name__ == "__main__":
    unittest.main()
