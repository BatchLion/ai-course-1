import math
import unittest

from solution import MockGenerator, run_rag, validate_answer


VALID_RETRIEVED = [
    {"citation_id": "c1", "facts": {"refund_rule": "提供订单号"}, "score": 0.9}
]


class Lesson13Tests(unittest.TestCase):
    def test_answerable_result_has_current_citation_and_trace(self):
        run = run_rag(VALID_RETRIEVED, MockGenerator())
        self.assertTrue(run["result"]["answerability"])
        self.assertEqual(run["result"]["citation_ids"], ["c1"])
        self.assertEqual(run["trace"]["decision"], "generate")
        self.assertIsNone(run["trace"]["refusal_reason"])

    def test_unknown_citation_is_rejected(self):
        answer = {
            "answer": "事实",
            "answerability": True,
            "citation_ids": ["outside"],
            "refusal_reason": None,
        }
        with self.assertRaisesRegex(ValueError, "unknown citations"):
            validate_answer(answer, VALID_RETRIEVED)

    def test_integer_is_not_accepted_as_boolean(self):
        answer = {
            "answer": "",
            "answerability": 1,
            "citation_ids": [],
            "refusal_reason": "no_evidence",
        }
        with self.assertRaisesRegex(ValueError, "boolean"):
            validate_answer(answer, [])

    def test_refusal_cannot_smuggle_factual_answer(self):
        answer = {
            "answer": "其实需要两天",
            "answerability": False,
            "citation_ids": [],
            "refusal_reason": "no_evidence",
        }
        with self.assertRaisesRegex(ValueError, "must not contain"):
            validate_answer(answer, [])

    def test_non_finite_score_is_rejected(self):
        bad = [{"citation_id": "bad", "facts": {}, "score": math.nan}]
        with self.assertRaisesRegex(ValueError, "finite"):
            run_rag(bad, MockGenerator())

    def test_pre_generation_failures_share_reason_with_trace(self):
        generator = MockGenerator()
        runs = [
            run_rag([], generator),
            run_rag(
                [{"citation_id": "low", "facts": {"refund_rule": "x"}, "score": 0.1}],
                generator,
            ),
            run_rag(
                [
                    {"citation_id": "a", "facts": {"days": 2}, "score": 0.9},
                    {"citation_id": "b", "facts": {"days": 5}, "score": 0.9},
                ],
                generator,
            ),
        ]
        self.assertEqual(generator.call_count, 0)
        self.assertEqual(
            [run["result"]["refusal_reason"] for run in runs],
            ["no_evidence", "low_score", "conflicting_evidence"],
        )
        for run in runs:
            self.assertEqual(run["result"]["refusal_reason"], run["trace"]["refusal_reason"])
            self.assertEqual(run["trace"]["decision"], "refuse")


if __name__ == "__main__":
    unittest.main()
