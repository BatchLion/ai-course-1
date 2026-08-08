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

    def test_source_and_clean_hash_have_distinct_meaning(self):
        raw = "\ufeff退款　材料"
        item = clean_record({"doc_id": "d", "source_uri": "x", "text": raw})
        self.assertEqual(item["original_text"], raw)
        self.assertNotEqual(item["source_content_hash"], item["clean_content_hash"])

    def test_excessive_shrink_is_flagged_and_not_admitted(self):
        raw = "\x00" * 10 + "有效"
        item = clean_record({"doc_id": "d", "source_uri": "x", "text": raw})
        self.assertFalse(item["admitted"])
        self.assertEqual(item["original_text"], raw)
        self.assertIn("length_reduction_gt_60_percent", item["quality_rules"])

    def test_duplicate_keeps_original_source_mapping(self):
        rows = analyze_documents(
            [
                {"doc_id": "first", "source_uri": "a.md", "text": "相同　正文"},
                {"doc_id": "second", "source_uri": "b.md", "text": "相同 正文"},
            ]
        )
        self.assertEqual(rows[1]["duplicate_of"], "first")
        self.assertEqual(rows[1]["duplicate_source_uri"], "a.md")

    def test_rejected_document_cannot_become_duplicate_canonical(self):
        rows = analyze_documents(
            [
                {"doc_id": "bad", "source_uri": "bad.md", "text": "\x00" * 10 + "有效"},
                {"doc_id": "good", "source_uri": "good.md", "text": "有效"},
            ]
        )
        self.assertIsNone(rows[1]["duplicate_of"])
        self.assertTrue(rows[1]["admitted"])


if __name__ == "__main__":
    unittest.main()
