import tempfile
import unittest
from pathlib import Path
from runtime import safe_path, validate, secure_html, catalog, CSP, package


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def test_path_confinement(self):
        for p in ("../outside", "/etc/passwd", ".env"):
            with self.assertRaises(ValueError):
                safe_path(self.root, p)
        (self.root / "link").symlink_to("/etc", target_is_directory=True)
        with self.assertRaises(ValueError):
            safe_path(self.root, "link/passwd")

    def test_missing_index(self):
        self.assertTrue(validate(self.root))

    def test_missing_assets(self):
        (self.root / "index.html").write_text('<html><head></head><body><script type="module" src="./app.js"></script></body></html>')
        self.assertTrue(validate(self.root))
        (self.root / "app.js").write_text('document.body.dataset.appReady = "true";')
        self.assertEqual(validate(self.root), [])

    def test_syntax_errors(self):
        (self.root / "index.html").write_text("<html><head></head><body></body></html>")
        (self.root / "app.js").write_text("const = ;")
        (self.root / "data.json").write_text("{oops}")
        self.assertEqual(len(validate(self.root)), 2)

    def test_remote_and_inline_assets_rejected(self):
        (self.root / "index.html").write_text('<html><head><script src="https://example.com/app.js"></script><style>body{}</style></head><body></body></html>')
        self.assertEqual(len(validate(self.root)), 2)

    def test_package_keeps_all_source_apps_but_not_prompts(self):
        apps = self.root / "apps"
        dist = self.root / "dist"
        for name in ("budgeting", "inventory"):
            src = apps / name / "src"
            src.mkdir(parents=True)
            (src / "index.html").write_text("<html><head></head><body>App</body></html>")
            (src.parent / "prompt.md").write_text("Not for publication")
        (apps / "calendar").mkdir()
        (apps / "calendar" / "prompt.md").write_text("No source yet")
        self.assertEqual(package(apps, dist, "budgeting"), ["budgeting", "inventory"])
        self.assertTrue((dist / "inventory" / "index.html").is_file())
        self.assertFalse((dist / "calendar").exists())
        self.assertFalse((dist / "budgeting" / "prompt.md").exists())
        self.assertNotIn(CSP, (apps / "budgeting" / "src" / "index.html").read_text())
        with self.assertRaises(ValueError):
            package(apps, dist, "calendar")
        with self.assertRaises(ValueError):
            package(apps, dist, "../bad")

    def test_security_policy_and_catalog(self):
        app = self.root / "calendar"
        app.mkdir()
        (app / "index.html").write_text("<html><head></head><body>Calendar</body></html>")
        secure_html(app)
        self.assertIn(CSP, (app / "index.html").read_text())
        catalog(self.root, ["calendar"])
        self.assertIn('href="./calendar/"', (self.root / "index.html").read_text())
        self.assertIn("calendar", (self.root / "catalog.json").read_text())


if __name__ == "__main__":
    unittest.main()
