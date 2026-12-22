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
