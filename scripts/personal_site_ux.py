"""Shared, dependency-free accessibility refinements for generated personal pages."""
import re
from urllib.parse import urlsplit

STYLE = """<style id="personal-ux">
.skip-link{position:absolute;left:16px;top:8px;z-index:10;background:#141414;color:#fff;padding:10px 16px;transform:translateY(-200%)}
.skip-link:focus{transform:none}
#main-content:focus{outline:none}
.hero-proof{font-size:14px;line-height:1.8;margin:0 auto 16px;max-width:650px;color:var(--muted)}
.hero-proof a,.activity-list a{color:var(--fg);text-decoration:underline;text-underline-offset:3px}
.copy-email{font:inherit;cursor:pointer;border:1px solid var(--line);background:var(--bg);color:var(--fg);padding:8px 12px;margin-left:8px}
.copy-email:focus-visible{outline:2px solid currentColor;outline-offset:3px}
.copy-status{display:block;color:var(--muted);font-size:14px}
@media(max-width:650px){
header nav{width:100%;gap:0 12px;font-size:14px;white-space:normal}
header nav a,header nav .lang-toggle{display:inline-flex;align-items:center;min-height:44px;font-size:14px;padding:0 4px}
header nav .lang-toggle{padding:0 8px}
html[lang=ko] .hero h1,html[lang=ko] .detail-hero h1{letter-spacing:-.04em}
.hero-proof{margin-left:0}
}
@media(max-width:350px){header nav{font-size:13px;gap:0 8px}header nav a,header nav .lang-toggle{font-size:13px}}
</style>"""

def enhance_personal_page(html, lang):
    if 'id="personal-ux"' in html:
        return html
    label = "본문 바로가기" if lang == "ko" else "Skip to main content"
    html, n = re.subn(r"<body>", f'<body><a class="skip-link" href="#main-content">{label}</a>', html, count=1)
    assert n == 1
    html, n = re.subn(r"<main>", '<main id="main-content" tabindex="-1">', html, count=1)
    assert n == 1
    html = html.replace("</head>", STYLE + "</head>", 1)
    # Retain the approved design and use the declared system fallbacks deliberately.
    html = html.replace('"Pretendard",','')
    # Only normalize existing arrow glyphs on simple text links. No changes to URLs.
    def arrow(match):
        start, href, label, end = match.groups()
        parts = urlsplit(href)
        external = parts.scheme == "mailto" or (parts.netloc and parts.netloc != "yeongseon.dev")
        return start + label + ("↗" if external else "→") + end
    html = re.sub(r'(<a\b[^>]*href="([^"]+)"[^>]*>)([^<>]*?)[↗→](</a>)', arrow, html)
    # Consistent breadcrumb style for 1st-level details.
    def crumb(match):
        href, title = match.groups()
        home = "홈" if lang == "ko" else "Home"
        return f'<div class="detail-top"><a class="back" href="{href}">{home}</a><span>/</span><span>{title}</span></div><h1>{title}</h1>'
    html = re.sub(r'<a class="back" href="([^"]+)">← (?:Back to home|처음으로)</a><h1>([^<]+)</h1>', crumb, html)
    return html
