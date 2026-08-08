import unittest

from solution import build_portfolio, demo_projects, safe_local_url


class StaticPortfolioTests(unittest.TestCase):
    def test_success_builds_semantic_offline_cards(self) -> None:
        projects, targets = demo_projects()
        document = build_portfolio(projects, targets)
        self.assertEqual(document.count("<article "), 3)
        for landmark in ("<header", "<nav", "<main", "<footer"):
            self.assertIn(landmark, document)
        self.assertNotIn("<script", document.casefold())

    def test_failure_rejects_dangerous_or_broken_urls(self) -> None:
        for url in ("javascript:alert(1)", "https://evil.example/x", "/etc/passwd", "../secret"):
            self.assertFalse(safe_local_url(url), url)
        projects, targets = demo_projects()
        projects[0]["case_url"] = "cases/missing.html"
        with self.assertRaisesRegex(ValueError, "broken_url"):
            build_portfolio(projects, targets)

    def test_engineering_invariant_escapes_untrusted_content(self) -> None:
        projects, targets = demo_projects()
        projects[0]["title"] = '<img src=x onerror="alert(1)">'
        document = build_portfolio(projects, targets)
        self.assertNotIn("<img", document)
        self.assertIn("&lt;img", document)
        self.assertNotIn("http://", document)
        self.assertNotIn("https://", document)


if __name__ == "__main__":
    unittest.main(verbosity=2)
