"""Focused tests for the retired guide's public artifact."""
import tempfile
import unittest
from pathlib import Path

from stage_retired_guide import GUIDE_URL, MARKER, NOTICE, stage_retired_guide


class RetiredGuideTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.site = Path(self.temp.name)
        self.not_found = self.site / "404.html"
        self.not_found.write_text("<html><body><h1>Not found</h1></body></html>")
        self.notice = self.site / GUIDE_URL.strip("/") / "index.html"
        self.other = self.site / "other.html"
        self.other.write_text("<html>unrelated public documentation</html>")

    def test_notice_and_scoped_404(self):
        stage_retired_guide(self.site)
        self.assertEqual(self.notice.read_text(), NOTICE)
        self.assertIn('content="noindex, follow"', NOTICE)
        self.assertNotIn("github.com/yeongseon/azure-functions-practical-guide", NOTICE)
        self.assertIn("path.startsWith(root) && path !== root", self.not_found.read_text())
        self.assertIn("window.location.replace(root)", self.not_found.read_text())
        self.assertIn("<h1>Not found</h1>", self.not_found.read_text())
        self.assertEqual(self.other.read_text(), "<html>unrelated public documentation</html>")

    def test_idempotent(self):
        stage_retired_guide(self.site)
        first = self.not_found.read_text()
        stage_retired_guide(self.site)
        self.assertEqual(self.not_found.read_text(), first)
        self.assertEqual(first.count(MARKER), 1)

    def test_refuses_stale_output(self):
        self.notice.parent.mkdir(parents=True)
        self.notice.write_text("stale guide output")
        with self.assertRaisesRegex(ValueError, "Stale guide output"):
            stage_retired_guide(self.site)
        self.assertNotIn(MARKER, self.not_found.read_text())

    def test_missing_body_fails(self):
        self.not_found.write_text("<html>")
        with self.assertRaisesRegex(ValueError, "closing tag"):
            stage_retired_guide(self.site)
        self.assertFalse(self.notice.exists())
