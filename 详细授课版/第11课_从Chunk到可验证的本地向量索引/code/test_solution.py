import unittest

from solution import demo_index, search


class Lesson11Tests(unittest.TestCase):
    def test_public_search_returns_stable_top_k(self):
        result = search(demo_index(), [1.0, 0.0], "source-v1", "config-v1", "public", {"category": "faq"})
        self.assertEqual([row["chunk_id"] for row in result["results"]], ["public-a", "public-b"])
        self.assertEqual(result["trace"], {"candidates_after": 2, "candidates_before": 3})

    def test_stale_source_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "stale source"):
            search(demo_index(), [1.0, 0.0], "old", "config-v1", "public")

    def test_unknown_access_returns_empty(self):
        result = search(demo_index(), [1.0, 0.0], "source-v1", "config-v1", "guest")
        self.assertEqual(result["results"], [])

    def test_filtered_bad_vector_is_never_read(self):
        result = search(demo_index(), [1.0, 0.0], "source-v1", "config-v1", "public")
        self.assertEqual(len(result["results"]), 2)
        with self.assertRaisesRegex(ValueError, "invalid vector"):
            search(demo_index(), [1.0, 0.0], "source-v1", "config-v1", "internal")

    def test_unsupported_filter_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported filters"):
            search(demo_index(), [1.0, 0.0], "source-v1", "config-v1", "public", {"raw_text": "secret"})


if __name__ == "__main__":
    unittest.main()
