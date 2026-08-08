import unittest

from solution import MockGenerator, run_rag, validate_answer


class Lesson13Tests(unittest.TestCase):
    def test_answerable_result_has_current_citation(self):
        retrieved = [{"citation_id": "c1", "facts": {"refund_rule": "提供订单号"}, "score": 0.9}]
        result = run_rag(retrieved, MockGenerator())
        self.assertTrue(result["answerability"])
        self.assertEqual(result["citation_ids"], ["c1"])

    def test_unknown_citation_is_rejected(self):
        answer = {
            "answer": "事实",
            "answerability": True,
            "citation_ids": ["outside"],
            "refusal_reason": None,
        }
        with self.assertRaisesRegex(ValueError, "unknown citations"):
            validate_answer(answer, [{"citation_id": "inside"}])

    def test_refusal_cannot_smuggle_factual_answer(self):
        answer = {
            "answer": "其实需要两天",
            "answerability": False,
            "citation_ids": [],
            "refusal_reason": "no_evidence",
        }
        with self.assertRaisesRegex(ValueError, "must not contain"):
            validate_answer(answer, [])

    def test_pre_generation_failures_do_not_call_generator(self):
        generator = MockGenerator()
        no_evidence = run_rag([], generator)
        low_score = run_rag(
            [{"citation_id": "low", "facts": {"refund_rule": "x"}, "score": 0.1}],
            generator,
        )
        conflict = run_rag(
            [
                {"citation_id": "a", "facts": {"days": 2}, "score": 0.9},
                {"citation_id": "b", "facts": {"days": 5}, "score": 0.9},
            ],
            generator,
        )
        self.assertEqual(generator.call_count, 0)
        self.assertEqual(
            [no_evidence["refusal_reason"], low_score["refusal_reason"], conflict["refusal_reason"]],
            ["no_evidence", "low_score", "conflicting_evidence"],
        )


if __name__ == "__main__":
    unittest.main()
