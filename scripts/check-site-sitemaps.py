"""Check staged sitemap routing without changing canonical URLs or lastmod dates."""
import argparse
from pathlib import Path
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"

def verify(root, base):
    root = root.resolve()
    expected = urlsplit(base)
    def local(url):
        parts = urlsplit(url)
        assert (parts.scheme, parts.netloc) == (expected.scheme, expected.netloc), url
        path = root / unquote(parts.path).lstrip("/")
        assert path.resolve().is_relative_to(root), url
        return path / "index.html" if parts.path.endswith("/") else path
    index_url = base.rstrip("/") + "/sitemap-index.xml"
    assert "Sitemap: " + index_url in (root / "robots.txt").read_text().splitlines()
    index = ET.parse(local(index_url)).getroot()
    assert index.tag == NS + "sitemapindex"
    children = [entry.findtext(NS + "loc") for entry in index]
    assert len(children) == len(set(children)) and children
    assert base.rstrip("/") + "/sitemap.xml" in children
    seen = set()
    for url in children:
        child = ET.parse(local(url)).getroot()
        assert child.tag == NS + "urlset", url
        entries = [entry.findtext(NS + "loc") for entry in child]
        assert entries, url
        for entry in entries:
            assert "/practical-guide/" not in entry, entry
            assert local(entry).is_file(), entry
        seen.update(entries)
    assert base.rstrip("/") + "/azure-functions-python/cookbook/" in seen
    print(f"Validated {len(children)} sitemaps and {len(seen)} unique published URLs")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--site-root", type=Path, required=True)
    p.add_argument("--base-url", required=True)
    args = p.parse_args()
    verify(args.site_root, args.base_url)
