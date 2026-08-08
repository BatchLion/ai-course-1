import unittest

from solution import parse_bytes, parse_front_matter, parse_many


class Lesson07Tests(unittest.TestCase):
    def test_markdown_metadata_and_body_are_separated(self):
        raw = b"---\ntitle: Guide\ntags: refund, service\n---\nBody"
        result = parse_bytes("guide.md", raw)
        self.assertEqual(result["metadata"]["tags"], ["refund", "service"])
        self.assertEqual(result["text"], "Body")
        self.assertNotIn("---", result["text"])

    def test_unknown_format_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported format"):
            parse_bytes("guide.pdf", b"content")

    def test_unclosed_front_matter_enters_rejected(self):
        result = parse_many([("bad.md", b"---\ntitle: Broken\nBody")])
        self.assertEqual(len(result["parsed"]), 0)
        self.assertIn("unclosed", result["rejected"][0]["error"])

    def test_no_front_matter_is_valid(self):
        metadata, body = parse_front_matter("Plain body")
        self.assertEqual(metadata, {})
        self.assertEqual(body, "Plain body")

    def test_identifiers_are_stable_for_same_source(self):
        first = parse_bytes("same.txt", b"same bytes")
        second = parse_bytes("same.txt", b"same bytes")
        self.assertEqual(first["doc_id"], second["doc_id"])
        self.assertEqual(first["content_hash"], second["content_hash"])


if __name__ == "__main__":
    unittest.main()
