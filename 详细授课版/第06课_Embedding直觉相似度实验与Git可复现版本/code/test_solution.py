import math
import unittest

from solution import cosine, embed, rank


class Lesson06Tests(unittest.TestCase):
    def test_embedding_is_normalized_and_deterministic(self):
        first = embed("退款 材料")
        second = embed("退款 材料")
        self.assertEqual(first, second)
        self.assertAlmostEqual(math.sqrt(sum(value * value for value in first)), 1.0)

    def test_empty_text_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            embed(" -- ")

    def test_dimension_mismatch_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "dimension"):
            cosine([1.0], [1.0, 0.0])

    def test_tie_break_is_stable(self):
        documents = [
            {"doc_id": "b", "text": "退款 材料"},
            {"doc_id": "a", "text": "退款 材料"},
        ]
        self.assertEqual([row["doc_id"] for row in rank("退款 材料", documents)], ["a", "b"])

    def test_hard_negative_remains_visible(self):
        rows = rank(
            "退款 材料",
            [
                {"doc_id": "positive", "text": "退款 所需 材料"},
                {"doc_id": "negative", "text": "退款 不需要 材料"},
            ],
        )
        self.assertEqual(rows[0]["score"], rows[1]["score"])


if __name__ == "__main__":
    unittest.main()
