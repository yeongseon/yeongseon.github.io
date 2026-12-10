#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
# ─── How to run ───
# Run: python3 scripts/lint_doc_links.py [--verify-refs]
# Or: uv run scripts/lint_doc_links.py [--verify-refs]
# ──────────────────
"""Reject known mutable refs in third-party GitHub documentation citations.

Adapted from azure-functions-logging-python/tools/lint_doc_links.py for #9.
Only docs/**/*.md is scanned; yeongseon-owned links intentionally track source.
Unknown refs are accepted as potential tags, not proven immutable. Optional
network checks fail on HTTP 404; other failures are reported as unverified.
"""

from __future__ import annotations

import argparse
import functools
import re
import sys
from pathlib import Path
from typing import Final
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MUTABLE_REFS: Final = frozenset({
    "main", "master", "head", "dev", "develop", "trunk", "latest", "next",
    "stable", "gh-pages",
})
LINK: Final = re.compile(
    r"https://(?:github\.com/(?P<owner>[^/\s]+)/[^/\s]+/(?:blob|tree|raw)"
    r"|raw\.githubusercontent\.com/(?P<raw_owner>[^/\s]+)/[^/\s]+)"
    r"/(?P<ref>[^/\s#)<>\"']+)(?:/[^\s#)<>\"']*)?"
)


@functools.cache
def verify_url(url: str) -> str | None:
    """Return a definitive missing-link error, warning on inconclusive checks."""
    request = Request(url, method="HEAD", headers={"User-Agent": "hub-doc-links"})
    try:
        # URLs come only from the fixed HTTPS GitHub hosts in LINK.
        with urlopen(request, timeout=10):
            return None
    except HTTPError as exc:
        if exc.code == 404:
            return f"HTTP 404: {url}"
        print(f"UNVERIFIED: HTTP {exc.code}: {url}", file=sys.stderr)
    except (URLError, TimeoutError, OSError) as exc:
        print(f"UNVERIFIED: {url}: {exc}", file=sys.stderr)
    return None


def check_links(text: str, source: str, *, verify_refs: bool = False) -> list[str]:
    """Report mutable refs and optionally missing third-party source URLs."""
    errors: list[str] = []
    for number, line in enumerate(text.splitlines(), start=1):
        for link in LINK.finditer(line):
            owner = link.group("owner") or link.group("raw_owner")
            if owner.casefold() == "yeongseon":
                continue
            ref = link.group("ref")
            if ref.casefold() in MUTABLE_REFS:
                errors.append(
                    f"{source}:{number}: mutable ref '{ref}': {link.group(0)}; "
                    "cite a release tag or full commit SHA"
                )
            elif verify_refs:
                error = verify_url(link.group(0))
                if error:
                    errors.append(f"{source}:{number}: {error}")
    return errors


def main() -> int:
    """Scan the hub's Markdown sources without installing dependencies."""
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument("--verify-refs", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    errors: list[str] = []
    for path in sorted((root / "docs").rglob("*.md")):
        errors.extend(check_links(
            path.read_text(encoding="utf-8"), path.relative_to(root).as_posix(),
            verify_refs=args.verify_refs,
        ))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Documentation links: no known mutable third-party GitHub refs found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
