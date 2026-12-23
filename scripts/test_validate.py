import tempfile
import unittest
from pathlib import Path
from validate import validate, validate_public_pages

class ValidationTests(unittest.TestCase):
    def check(self, body):
        return validate("<html><head><title>Test</title></head><body><h1>Test</h1>" + body + "</body></html>", Path.cwd())
    def test_good(self):
        self.assertEqual(self.check('<a href="#work">Work</a><section id="work"></section>'), [])
    def test_broken_anchor(self):
        self.assertIn("Broken section link", self.check('<a href="#missing">Work</a>'))
    def test_private_ip(self):
        self.assertIn("Non-public IPv4 address", self.check("192.0.2.1"))
    def test_duplicate_id(self):
        self.assertIn("Empty or duplicate ID", self.check('<div id="x"></div><div id="x"></div>'))
    def test_private_host(self):
        self.assertIn("Private host URL", self.check('<a href="https://example.local/">Link</a>'))
    def test_insecure_link(self):
        self.assertIn("Unsafe or non-HTTPS URL", self.check('<a href="http://example.com/">Link</a>'))

    def test_unapproved_email(self):
        self.assertIn("Unapproved email address", self.check('<a href="mailto:example@example.com">Email</a>'))
    def test_approved_email(self):
        self.assertEqual(self.check('<a href="mailto:contact@osirispc.com">Email</a>'), [])
    def test_legacy_repository_link(self):
        self.assertIn("Legacy repository link", self.check('<a href="https://github.com/osirispc/portfolio-site">Legacy</a>'))

    def test_unapproved_html_page(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "index.html").touch()
            self.assertEqual(validate_public_pages(root), [])
            (root / "archive").mkdir()
            (root / "archive" / "index.html").touch()
            self.assertIn("Unexpected public HTML page", validate_public_pages(root))

if __name__ == "__main__":
    unittest.main()
