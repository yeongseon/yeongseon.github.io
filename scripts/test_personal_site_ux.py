"""Regression tests for bilingual personal UX and sitemap staging."""
import json
import tempfile
import unittest
from pathlib import Path
import importlib.util
import sys
from personal_site_ux import enhance_personal_page
from stage_mentoring_projects import render_mentoring_projects, RECORDS

ROOT=Path(__file__).resolve().parent.parent

class PersonalUXTest(unittest.TestCase):
    def test_public_home(self):
        for prefix,lang in [("", "en"),("ko/", "ko")]:
            html=(ROOT/"personal-site"/prefix/"index.html").read_text()
            rendered=enhance_personal_page(html,lang)
            self.assertIn('id="main-content"',rendered)
            self.assertIn('class="skip-link"',rendered)
            self.assertIn('min-height:44px',rendered)
            self.assertIn('href="/azure-functions-python/"',rendered)
            self.assertIn('https://www.linkedin.com/in/yeongseonchoe/',rendered)
            self.assertEqual(rendered,enhance_personal_page(rendered,lang))
            self.assertNotIn('azure-functions-practical-guide',rendered)

    def test_arrow_and_breadcrumb(self):
        html='<head></head><body><main><a class="back" href="../">← Back to home</a><h1>About</h1><a href="/tech/">Tech ↗</a><a href="https://github.com/">GitHub →</a></main></body>'
        output=enhance_personal_page(html,"en")
        self.assertIn('Home</a><span>/</span><span>About',output)
        self.assertIn('Tech →</a>',output)
        self.assertIn('GitHub ↗</a>',output)

    def test_archives_preserve_all_projects(self):
        projects=json.loads(RECORDS.read_text())
        with tempfile.TemporaryDirectory() as directory:
            site=Path(directory)
            for prefix in ("","ko/"):
                path=site/prefix/"education/index.html"
                path.parent.mkdir(parents=True)
                path.write_text((ROOT/"personal-site"/prefix/"education/index.html").read_text())
            urls=[]
            render_mentoring_projects(site,urls)
            self.assertEqual(len(urls),2*(len(projects)+1))
            for prefix in ("","ko/"):
                archive=(site/prefix/"education/projects/index.html").read_text()
                for group in ("hanium","maritime","other"):
                    self.assertIn(f'id="{group}"',archive)
                for project in projects:
                    self.assertIn(f'/{prefix}education/projects/{project["slug"]}/',archive)
                self.assertIn('class="lang-toggle"',archive)

if __name__=="__main__":
    unittest.main()
