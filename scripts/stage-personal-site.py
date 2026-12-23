#!/usr/bin/env python3
"""Overlay the approved personal site without replacing existing documentation."""
import argparse
import re
import shutil
import struct
import xml.etree.ElementTree as ET
from pathlib import Path
from stage_mentoring_projects import render_mentoring_projects

ROOT = Path(__file__).resolve().parent.parent / "personal-site"
BASE = "https://yeongseon.dev/"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
ROUTES = ("", "about/", "tech/", "education/", "records/", "contact/")
EVIDENCE = ("ack", "appreciation", "army-2022", "confirmation-1", "confirmation-2",
            "confirmation-3", "confirmation-4", "itops", "kibwa-2022", "kibwa-2023", "ossca-2022", "university-2021")
BEACON = """<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "325f7a8be7f445f3996e61acb209f46c"}'></script>"""

def raster_pdf(jpeg, output):
    """Create a one-page PDF from the already-redacted JPEG; no source text layer."""
    data = jpeg.read_bytes()
    i = 2
    assert data[:2] == b'\xff\xd8'
    while i < len(data):
        assert data[i] == 255
        while data[i] == 255: i += 1
        marker = data[i]; i += 1
        size = int.from_bytes(data[i:i+2], 'big')
        if marker in (0xc0, 0xc1, 0xc2):
            bits, h, w, components = struct.unpack(">BHHB", data[i+2:i+8])
            break
        i += size
    else: raise ValueError("No JPEG frame")
    assert bits == 8 and components in (1, 3)
    pw, ph = (595, 595*h/w) if w >= h else (842*w/h, 842)
    stream = f"q {pw:.3f} 0 0 {ph:.3f} 0 0 cm /Im0 Do Q\n".encode()
    color = "/DeviceGray" if components == 1 else "/DeviceRGB"
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pw:.3f} {ph:.3f}] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>".encode(),
        f"<< /Type /XObject /Subtype /Image /Width {w} /Height {h} /ColorSpace {color} /BitsPerComponent 8 /Filter /DCTDecode /Length {len(data)} >>\nstream\n".encode()+data+b"\nendstream",
        f"<< /Length {len(stream)} >>\nstream\n".encode()+stream+b"endstream",
    ]
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"); offsets = [0]
    for n, obj in enumerate(objs, 1):
        offsets.append(len(out)); out.extend(f"{n} 0 obj\n".encode()+obj+b"\nendobj\n")
    xref=len(out)
    out.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]: out.extend(f"{offset:010d} 00000 n \n".encode())
    out.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    output.write_bytes(out)

def apply_branding(site, urls):
    """Use a single visual identity on personal pages, without affecting docs."""
    brand_path = "assets/brand"
    dest = site / brand_path
    dest.mkdir(parents=True, exist_ok=True)
    for filename in ("logo.png", "favicon-48.png", "favicon-32.png",
                     "apple-touch-icon.png", "favicon.ico",
                     "share-ko-v1.png", "share-en-v1.png",
                     "share-ko-v2.png", "share-en-v2.png"):
        shutil.copy2(ROOT / brand_path / filename, dest / filename)
    for url in urls:
        route = url.removeprefix(BASE)
        path = site / route / "index.html"
        content = path.read_text(encoding="utf-8")
        lang = "ko" if route.startswith("ko/") else "en"
        alt = ("최영선 — 소프트웨어 엔지니어 · 멘토" if lang == "ko"
               else "Yeongseon Choe — Software Engineer · Mentor")
        image = BASE + brand_path + "/share-" + lang + "-v2.png"
        metadata = f'''
<link rel="icon" href="/{brand_path}/favicon.ico?v=2">
<link rel="icon" type="image/png" sizes="32x32" href="/{brand_path}/favicon-32.png?v=2">
<link rel="icon" type="image/png" sizes="48x48" href="/{brand_path}/favicon-48.png?v=2">
<link rel="apple-touch-icon" sizes="180x180" href="/{brand_path}/apple-touch-icon.png?v=2">
<meta property="og:site_name" content="yeongseon.dev">
<meta property="og:image" content="{image}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:image" content="{image}">
<meta name="twitter:image:alt" content="{alt}">
<style id="personal-brand">header a.logo{{display:inline-flex;align-items:center;gap:7px;white-space:nowrap}}header a.logo img{{width:25px;height:25px;display:block;flex:none}}@media(max-width:650px){{header a.logo{{gap:5px}}header a.logo img{{width:20px;height:20px}}}}@media(max-width:380px){{header a.logo img{{display:none}}}}</style>
'''
        if 'id="personal-brand"' in content:
            continue
        content, count = re.subn(r'(<meta name="twitter:card" content=")summary(">)',
                                 r'\g<1>summary_large_image\2', content)
        assert count == 1, f"Missing or duplicate Twitter card: {path}"
        content, count = re.subn(r'(<a class="logo" href="[^"]+">)yeongseon\.dev(</a>)',
                                 lambda m: m[1] + '<img src="/assets/brand/favicon-48.png?v=2" width="25" height="25" alt="">yeongseon.dev' + m[2],
                                 content)
        assert count == 1, f"Missing or duplicate site logo: {path}"
        content, count = re.subn(r'</head>', lambda m: metadata + m[0], content, count=1)
        assert count == 1, f"Missing head: {path}"
        path.write_text(content, encoding="utf-8")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--site-root",type=Path,default=Path("site"))
    site=p.parse_args().site_root
    assert site.is_dir()
    urls=[]
    for prefix in ("", "ko/"):
        for route in ROUTES:
            path=prefix+route+"index.html"
            target=site/path; target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(ROOT/path,target); urls.append(BASE+prefix+route)
    render_mentoring_projects(site, urls)
    apply_branding(site, urls)
    dest=site/"assets/awards"; dest.mkdir(parents=True,exist_ok=True)
    for name in EVIDENCE:
        source=ROOT/"assets/awards"/(name+".jpg")
        target=dest/source.name
        shutil.copy2(source,target); raster_pdf(target,target.with_suffix(".pdf"))
    ET.register_namespace("",NS)
    s=site/"sitemap.xml"; tree=ET.parse(s); root=tree.getroot()
    assert root.tag==f"{{{NS}}}urlset"
    existing={entry.findtext(f"{{{NS}}}loc") for entry in root}
    for url in urls:
        if url not in existing:
            ET.SubElement(ET.SubElement(root,f"{{{NS}}}url"),f"{{{NS}}}loc").text=url
    tree.write(s,encoding="utf-8",xml_declaration=True)
    robots=site/"robots.txt"
    old=robots.read_text() if robots.exists() else "User-agent: *\nAllow: /\n"
    sitemap="Sitemap: "+BASE+"sitemap-index.xml"
    if sitemap not in old.splitlines(): robots.write_text(old.rstrip()+"\n"+sitemap+"\n")
    for path in site.rglob("*.html"):
        text=path.read_text(encoding="utf-8")
        if "static.cloudflareinsights.com/beacon.min.js" not in text and re.search(r"</body>",text,re.I):
            path.write_text(re.sub(r"</body>",lambda m: BEACON+m.group(),text,count=1,flags=re.I),encoding="utf-8")
    print(f"stage-personal-site: {len(urls)} bilingual pages, {len(EVIDENCE)} redacted proofs")
if __name__=="__main__": main()
