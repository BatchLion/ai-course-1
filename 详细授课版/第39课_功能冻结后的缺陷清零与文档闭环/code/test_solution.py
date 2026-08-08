import tempfile
import unittest
from pathlib import Path

from solution import REQUIRED_ARTIFACTS, build_manifest, validate_manifest


def write_package(root: Path) -> None:
    contents = {
        "README.md": "# Runbook\n[Architecture](docs/architecture.md)\n",
        "docs/architecture.md": "# Architecture\n[Operations](operations.md)\n",
        "docs/limitations.md": "# Limitations\nOffline only.\n",
        "docs/operations.md": "# Operations\nRun checks.\n",
        "evidence/quality.json": '{"passed":true}\n',
        "evidence/security.json": '{"passed":true}\n',
    }
    for relative, content in contents.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


class FinalPackageTests(unittest.TestCase):
    def test_success_requires_complete_role_and_path_contract(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_package(root)
            manifest = build_manifest(root, version="v1.0.0")
            self.assertEqual(validate_manifest(root, manifest), [])
            self.assertEqual(
                {entry["role"]: entry["path"] for entry in manifest["files"]},
                REQUIRED_ARTIFACTS,
            )

    def test_failure_detects_missing_required_role_and_unlisted_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_package(root)
            manifest = build_manifest(root, version="v1.0.0")
            manifest["files"] = [e for e in manifest["files"] if e["role"] != "security_evidence"]
            errors = validate_manifest(root, manifest)
            self.assertIn("missing_role:security_evidence", errors)
            self.assertIn("unlisted_file:evidence/security.json", errors)

    def test_security_invariant_rejects_secret_environment_and_cache_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_package(root)
            manifest = build_manifest(root, version="v1.0.0")
            (root / ".env").write_text("API_KEY=TEST_VALUE\n", encoding="utf-8")
            cache = root / "__pycache__" / "state.pyc"
            cache.parent.mkdir()
            cache.write_bytes(b"compiled")
            errors = validate_manifest(root, manifest)
            self.assertIn("cache_or_environment_file:.env", errors)
            self.assertIn("sensitive_content:.env", errors)
            self.assertIn("cache_or_environment_file:__pycache__/state.pyc", errors)
            self.assertIn("unlisted_file:.env", errors)

    def test_engineering_invariant_checks_links_and_file_digest(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_package(root)
            manifest = build_manifest(root, version="v1.0.0")
            readme = root / "README.md"
            readme.write_text("# Runbook\n[Missing](docs/missing.md)\n", encoding="utf-8")
            errors = validate_manifest(root, manifest)
            self.assertIn("broken_link:README.md->docs/missing.md", errors)
            self.assertIn("digest_mismatch:README.md", errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
