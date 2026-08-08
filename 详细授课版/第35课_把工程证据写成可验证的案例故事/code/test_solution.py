import unittest

from solution import safe_relative_ref, valid_fixture, validate_projects


class EvidenceMapTests(unittest.TestCase):
    def test_success_accepts_versioned_traceable_project(self) -> None:
        projects, files = valid_fixture()
        self.assertEqual(validate_projects(projects, files), [])

    def test_failure_reports_missing_upstream_and_broken_reference(self) -> None:
        projects, files = valid_fixture()
        projects[0]["upstream"] = ""
        projects[0]["evidence"] = ["evidence/not-found.json"]
        errors = validate_projects(projects, files)
        self.assertIn("rag-copilot:missing:upstream", errors)
        self.assertIn("rag-copilot:broken_ref:evidence/not-found.json", errors)

    def test_engineering_invariant_rejects_unsafe_or_unproved_claims(self) -> None:
        self.assertFalse(safe_relative_ref("/tmp/report.json"))
        self.assertFalse(safe_relative_ref("../secret.txt"))
        projects, files = valid_fixture()
        projects[0]["claims"] = [{"text": "性能提升50%", "evidence_ref": ""}]
        errors = validate_projects(projects, files)
        self.assertIn("rag-copilot:claim-0:missing_safe_evidence", errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
