import unittest

from solution import admission_list, profile


class Lesson10Tests(unittest.TestCase):
    def setUp(self):
        self.chunks = [
            {"chunk_id": "ok", "doc_id": "d1", "text": "abc", "metadata": {"access_level": "public"}},
            {"chunk_id": "bad", "doc_id": "d2", "text": "abcdef", "metadata": {}},
        ]

    def test_profile_reports_distribution_and_coverage(self):
        report = profile(self.chunks, {"d1", "d2", "d3"})
        self.assertEqual(report["count"], 2)
        self.assertEqual(report["document_coverage"], 0.667)
        self.assertEqual(report["invalid_access_chunk_ids"], ["bad"])

    def test_empty_chunks_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "no chunks"):
            profile([], {"d1"})

    def test_empty_expected_docs_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "expected_docs"):
            profile(self.chunks, set())

    def test_invalid_access_is_not_silently_promoted(self):
        self.assertEqual(admission_list(self.chunks), ["ok"])
        self.assertEqual(self.chunks[1]["metadata"], {})


if __name__ == "__main__":
    unittest.main()
