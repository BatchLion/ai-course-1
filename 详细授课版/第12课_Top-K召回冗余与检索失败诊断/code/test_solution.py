import unittest

from solution import evaluate, hit_at_k, limit_per_document, reciprocal_rank


class Lesson12Tests(unittest.TestCase):
    def test_metric_definitions(self):
        self.assertEqual(hit_at_k(["faq", "policy"], {"policy"}, 2), 1)
        self.assertEqual(reciprocal_rank(["faq", "policy"], {"policy"}), 0.5)
        self.assertEqual(reciprocal_rank(["faq"], {"missing"}), 0.0)

    def test_invalid_k_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "k"):
            hit_at_k(["a"], {"a"}, 0)

    def test_empty_cases_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            evaluate([], 5)

    def test_limit_preserves_order_and_caps_each_document(self):
        rows = [
            {"chunk_id": "a1", "doc_id": "a"},
            {"chunk_id": "a2", "doc_id": "a"},
            {"chunk_id": "a3", "doc_id": "a"},
            {"chunk_id": "b1", "doc_id": "b"},
        ]
        selected = limit_per_document(rows, 2)
        self.assertEqual([row["chunk_id"] for row in selected], ["a1", "a2", "b1"])
        self.assertLessEqual(sum(row["doc_id"] == "a" for row in selected), 2)

    def test_limiting_does_not_mutate_original_ranking(self):
        rows = [{"chunk_id": "a1", "doc_id": "a"}, {"chunk_id": "a2", "doc_id": "a"}]
        before = list(rows)
        limit_per_document(rows, 1)
        self.assertEqual(rows, before)


if __name__ == "__main__":
    unittest.main()
