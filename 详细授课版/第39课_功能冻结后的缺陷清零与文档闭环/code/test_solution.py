import os
import tempfile
import unittest
from pathlib import Path

from solution import build_manifest, validate_manifest


class FinalManifestTests(unittest.TestCase):
    def test_success_validates_unchanged_non_empty_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("runbook", encoding="utf-8")
            manifest = build_manifest(root, ["README.md"], version="v1.0.0")
            self.assertEqual(validate_manifest(root, manifest), [])

    def test_failure_detects_content_change(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / "report.json"
            path.write_text('{"ok":true}', encoding="utf-8")
            manifest = build_manifest(root, ["report.json"], version="v1.0.0")
            path.write_text('{"ok":false}', encoding="utf-8")
            errors = validate_manifest(root, manifest)
            self.assertIn("digest_mismatch:report.json", errors)

    def test_engineering_invariant_rejects_traversal_and_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            outside = root.parent / f"{root.name}-outside.txt"
            outside.write_text("outside", encoding="utf-8")
            try:
                link = root / "linked.txt"
                os.symlink(outside, link)
                manifest = {"schema": "final-manifest.v1", "version": "v1.0.0", "files": [{"path": "linked.txt", "size": 7, "sha256": "0" * 64}]}
                self.assertIn("symlink_or_escape:linked.txt", validate_manifest(root, manifest))
                traversal = {"schema": "final-manifest.v1", "version": "v1.0.0", "files": [{"path": "../outside.txt", "size": 1, "sha256": "0" * 64}]}
                self.assertIn("unsafe_path:../outside.txt", validate_manifest(root, traversal))
            finally:
                outside.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
