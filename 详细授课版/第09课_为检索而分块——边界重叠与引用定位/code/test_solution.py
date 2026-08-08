import unittest

from solution import chunk_documents, paragraph_chunks


class Lesson09Tests(unittest.TestCase):
    def test_short_heading_merges_with_same_heading_body(self):
        doc = {"doc_id": "d1", "text": "# 标题\n\n这是一段足够长的正文内容。"}
        chunks = paragraph_chunks(doc, min_size=8)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["metadata"]["heading_path"], ["标题"])

    def test_invalid_min_size_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "min_size"):
            paragraph_chunks({"doc_id": "d1", "text": "正文"}, min_size=0)

    def test_merge_never_crosses_heading_path(self):
        doc = {"doc_id": "d", "text": "# A\n\n短\n\n# B\n\n另一段足够长的正文。"}
        chunks = paragraph_chunks(doc, min_size=5)
        self.assertEqual([chunk["metadata"]["heading_path"] for chunk in chunks], [["A"], ["B"]])
        self.assertNotIn("# B", chunks[0]["text"])

    def test_positions_recover_exact_source_with_three_newlines(self):
        doc = {"doc_id": "d", "text": "# 标题\n\n\n正文内容足够长。"}
        chunk = paragraph_chunks(doc, min_size=8)[0]
        start = chunk["position"]["start"]
        end = chunk["position"]["end"]
        self.assertEqual(doc["text"][start:end], chunk["text"])
        self.assertIn("\n\n\n", chunk["text"])

    def test_chunks_never_cross_document_boundary(self):
        documents = [
            {"doc_id": "a", "text": "# A\n\n第一份文档正文很长。"},
            {"doc_id": "b", "text": "# B\n\n第二份文档正文很长。"},
        ]
        chunks = chunk_documents(documents, min_size=4)
        for chunk in chunks:
            other_text = "第二份" if chunk["doc_id"] == "a" else "第一份"
            self.assertNotIn(other_text, chunk["text"])

    def test_same_config_produces_stable_ids(self):
        doc = {"doc_id": "d", "text": "# 标题\n\n第一段内容。\n\n第二段内容。"}
        self.assertEqual(paragraph_chunks(doc, 4), paragraph_chunks(doc, 4))


if __name__ == "__main__":
    unittest.main()
