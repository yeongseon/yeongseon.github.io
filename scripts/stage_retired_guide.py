#!/usr/bin/env python3
"""Stage a public retirement notice without fetching the former guide."""
import argparse
import re
from pathlib import Path

GUIDE_URL = "/azure-functions-python/practical-guide/"
MARKER = 'id="retired-guide-redirect"'
NOTICE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, follow">
<title>Azure Functions Practical Guide — no longer available</title>
<style>
  body { font: 1rem/1.65 system-ui, sans-serif; max-width: 42rem; margin: 0 auto; padding: 3rem 1.5rem; color: #171717; background: #fff; }
  a { color: inherit; text-underline-offset: 0.2em; } h1 { line-height: 1.2; }
  section { border-top: 1px solid #ddd; margin-top: 2rem; padding-top: 1.5rem; }
  @media (prefers-color-scheme: dark) { body { color: #eee; background: #171717; } section { border-color: #555; } }
</style>
</head>
<body>
<main>
  <h1>Azure Functions Practical Guide</h1>
  <p>This guide is no longer available on this public website.</p>
  <p>For public examples and documentation, visit the <a href="/azure-functions-python/">Azure Functions DX Toolkit</a> or <a href="/azure-functions-python/cookbook/">Cookbook</a>.</p>
  <section lang="ko">
    <h2>공개 문서 제공 종료 안내</h2>
    <p>이 가이드의 공개 문서 제공은 종료되었습니다.</p>
    <p><a href="/azure-functions-python/">Azure Functions DX Toolkit</a> 또는 <a href="/azure-functions-python/cookbook/">Cookbook</a>에서 공개 자료를 확인할 수 있습니다.</p>
    <p><a href="/ko/">개인 홈페이지</a> · <a href="/">Home</a></p>
  </section>
</main>
</body>
</html>
"""
REDIRECT = """<script id="retired-guide-redirect">
(function() {
  const root = "/azure-functions-python/practical-guide/";
  const path = window.location.pathname;
  if (path.startsWith(root) && path !== root) {
    window.location.replace(root);
  }
})();
</script>"""


def stage_retired_guide(site_root: Path) -> None:
    if not site_root.is_dir():
        raise ValueError("Expected the generated site directory")
    site_root = site_root.resolve()
    notice_dir = site_root / GUIDE_URL.strip("/")
    if notice_dir.is_symlink() or not notice_dir.resolve().is_relative_to(site_root):
        raise ValueError("Unexpected retired guide path")
    notice = notice_dir / "index.html"
    if notice_dir.exists():
        # A stale local build must be cleaned instead of accidentally shipping
        # old guide material. The Pages workflow builds a fresh MkDocs artifact.
        entries = list(notice_dir.iterdir())
        if entries and (entries != [notice] or not notice.is_file() or
                        notice.is_symlink() or notice.read_text(encoding="utf-8") != NOTICE):
            raise ValueError("Stale guide output: run mkdocs build --clean before staging")

    not_found = site_root / "404.html"
    html = not_found.read_text(encoding="utf-8")
    if MARKER not in html:
        html, count = re.subn(r"</body\s*>", lambda m: REDIRECT + "\n" + m[0], html,
                              flags=re.IGNORECASE)
        if count != 1:
            raise ValueError("Expected one HTML body closing tag in generated 404.html")
        not_found.write_text(html, encoding="utf-8")

    notice_dir.mkdir(parents=True, exist_ok=True)
    notice.write_text(NOTICE, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site-root", type=Path, default=Path("site"))
    stage_retired_guide(parser.parse_args().site_root)
