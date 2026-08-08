import unittest

from solution import analyze_documents, clean_record, clean_text


class Lesson08Tests(unittest.TestCase):
    def test_cleaner_is_idempotent_and_preserves_structure(self):
        raw = "\ufeff退款　材料。\n\n\n见清单！\x00"
        once = clean_text(raw)
        self.assertEqual(clean_text(once), once)
        self.assertEqual(once, "退款 材料。\n\n见清单!")

    def test_non_string_is_rejected(self):
        with self.assertRaisesRegex(TypeError, "string"):
            clean_text(None)

    def test_excessive_shrink_is_flagged(self):
        item = clean_record({"doc_id": "d", "source_uri": "x", "text": "\x00" * 10 + "有效"})
        self.assertEqual(item["quality_flag"], "excessive_shrink")
        self.assertGreater(item["shrink_ratio"], 0.6)

    def test_duplicate_keeps_original_source_mapping(self):
        rows = analyze_documents(
            [
                {"doc_id": "first", "source_uri": "a.md", "text": "相同　正文"},
                {"doc_id": "second", "source_uri": "b.md", "text": "相同 正文"},
            ]
        )
        self.assertEqual(rows[1]["duplicate_of"], "first")
        self.assertEqual(rows[1]["duplicate_source_uri"], "a.md")


if __name__ == "__main__":
    unittest.main()
