"""Render the bilingual mentoring archive from verified, privacy-safe records."""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urljoin

BASE = "https://yeongseon.dev/"
RECORDS = Path(__file__).resolve().parent.parent / "personal-site" / "mentoring-projects.json"

def render_mentoring_projects(site, urls):
    projects = json.loads(RECORDS.read_text(encoding="utf-8"))
    assert len({p["slug"] for p in projects}) == len(projects)
    for project in projects:
        assert re.fullmatch(r"[0-9]{4}-[a-z0-9-]+", project["slug"])
        assert all(project[lang][field] for lang in ("ko", "en")
                   for field in ("program", "title", "summary", "role", "evidence"))
        assert all(bool(project["ko"].get(field)) == bool(project["en"].get(field))
                   for field in ("work", "mentoring", "result", "period"))
        assert all(len(link) == 3 and link[2].startswith("https://") for link in project.get("links", []))
    for lang in ("en", "ko"):
        ko = lang == "ko"
        prefix = "ko/" if ko else ""
        root = "/" + prefix
        edu = root + "education/"
        archive = edu + "projects/"
        template_path = site / prefix / "education/index.html"
        template = template_path.read_text(encoding="utf-8")
        head = template.split("</head>", 1)[0]
        header = re.search(r"<header>.*?</header>", template, re.S).group()
        footer = re.search(r"<footer\b.*?</footer>", template, re.S).group()
        labels = {
            "archive": "멘토링 프로젝트 기록" if ko else "Mentoring project archive",
            "seo_archive": "SW·AI 프로젝트 멘토링 사례" if ko else "Software & AI Project Mentoring Case Studies",
            "heading": "프로젝트 설명" if ko else "Project overview",
            "stack": "기술 스택" if ko else "Technology stack",
            "work": "프로젝트 수행 내용" if ko else "Project work",
            "role": "역할" if ko else "Role",
            "github": "GitHub 저장소" if ko else "GitHub repositories",
            "mentoring": "멘토링 수행 내용" if ko else "My mentoring role",
            "result": "성과" if ko else "Outcomes",
            "sources": "관련 자료" if ko else "Related evidence",
            "home": "멘토링" if ko else "Mentoring",
            "all": "전체 프로젝트 보기" if ko else "All projects",
            "awards": "수상 기록" if ko else "Awards",
            "contact": "프로젝트 멘토링 제안" if ko else "Propose project mentoring",
            "intro": "수상 여부와 관계없이 함께 진행한 프로젝트를 기록합니다. 팀의 개발 내용과 제가 수행한 멘토링, 확인된 성과를 구분해 정리했습니다." if ko else "Projects I have mentored, regardless of awards. Team development, my role, and documented outcomes are recorded separately.",
        }

        def page(route, title, description, body):
            target = BASE.rstrip("/") + route
            en_route = route.removeprefix("/ko") if ko else route
            ko_route = "/ko" + en_route
            safe_title = escape(title + (" | 최영선" if ko else " | Yeongseon Choe"), quote=True)
            desc = escape(description, quote=True)
            h = re.sub(r"<title>.*?</title>", lambda _: f"<title>{safe_title}</title>", head, flags=re.S)
            for attr, value in [("name", "description"), ("property", "og:description"), ("property", "og:title"), ("property", "og:url")]:
                content = safe_title if value == "og:title" else target if value == "og:url" else desc
                h = re.sub(rf'(<meta {attr}="{re.escape(value)}" content=")[^"]*(">)', lambda m: m[1]+content+m[2], h)
            h = re.sub(r'(<link rel="canonical" href=")[^"]*(">)', lambda m: m[1]+target+m[2], h)
            for locale, r in [("en", en_route), ("ko", ko_route), ("x-default", en_route)]:
                h = re.sub(rf'(<link rel="alternate" hreflang="{locale}" href=")[^"]*(">)',
                           lambda m: m[1]+BASE.rstrip("/")+r+m[2], h)
            # Keep the existing site's type, spacing, and breakpoints; long project titles
            # need a narrower size than the one-word section title.
            h += '<style>.mentoring-project .detail-hero{display:block}.mentoring-project.detail-rich .detail-hero h1{font-size:clamp(32px,4.6vw,62px);letter-spacing:-.05em;overflow-wrap:anywhere;margin:0 0 18px}.mentoring-project.detail-rich .detail-hero p{max-width:880px}.mentoring-project .detail-top{flex-wrap:wrap}.mentoring-project .year-list .line strong a{overflow-wrap:anywhere}.mentoring-project .year-list .line small{overflow-wrap:anywhere}</style>'
            nav = re.sub(r'href="([^"]+)"', lambda m: 'href="'+urljoin(edu,m[1])+'"', header)
            nav = re.sub(r'(<a class="lang-toggle"[^>]*href=")[^"]*(")', lambda m: m[1]+(en_route if ko else ko_route)+m[2], nav)
            html = h+"</head><body><div class=\"wrap\">"+nav+'<main><section class="detail detail-rich standalone mentoring-project">'+body+"</section></main>"+footer+"</div></body></html>"
            path = site / route.lstrip("/") / "index.html"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(html, encoding="utf-8")
            urls.append(target)

        def heading(title, content):
            return f'<div class="detail-heading"><h2>{escape(title)}</h2></div><div class="lead-copy"><p>{escape(content)}</p></div>'

        def breadcrumb(detail=False):
            return (f'<div class="detail-top"><a class="back" href="{edu}">{labels["home"]}</a>'
                    + (f'<span>/</span><a class="back" href="{archive}">{labels["archive"]}</a>' if detail else f'<span>/</span><span>{labels["archive"]}</span>')
                    + "</div>")

        rows = []
        for p in projects:
            q = p[lang]
            route = archive + p["slug"] + "/"
            metadata = " · ".join(filter(None, (q["program"], q.get("result"))))
            rows.append(f'<div class="line"><time>{p["year"]}</time><div><strong><a href="{route}">{escape(q["title"])}</a></strong><small>{escape(metadata)}</small></div></div>')
            title = q["title"]
            period = escape(q.get("period", str(p["year"])))
            body = breadcrumb(True) + f'<div class="detail-hero"><div class="entry-year">{period} · {escape(q["program"])}</div><h1>{escape(title)}</h1><p>{escape(q["summary"])}</p><p><strong>{labels["role"]}:</strong> {escape(q["role"])}</p></div>'
            if p.get("stack"):
                body += heading(q.get("stackLabel", labels["stack"]), " · ".join(p["stack"]))
            if q.get("work"):
                body += heading(labels["work"], q["work"])
            if q.get("mentoring"):
                body += heading(labels["mentoring"], q["mentoring"])
            if q.get("result"):
                body += heading(labels["result"], q["result"])
            github = [link for link in p.get("links", []) if link[2].startswith("https://github.com/")]
            other = [link for link in p.get("links", []) if link not in github]
            def link_list(items):
                return "".join(f'<p><a href="{escape(url, quote=True)}">{escape(kt if ko else et)} ↗</a></p>' for kt, et, url in items)
            if github:
                body += f'<div class="detail-heading"><h2>{labels["github"]}</h2></div><div class="lead-copy">{link_list(github)}</div>'
            body += heading(labels["sources"], q["evidence"])
            if other:
                body += f'<div class="lead-copy">{link_list(other)}</div>'
            body += f'<div class="detail-bottom"><div><a href="{archive}">{labels["all"]} →</a> · <a href="{root}records/">{labels["awards"]}</a></div><a class="solid" href="{root}contact/">{labels["contact"]}</a></div>'
            page(route, title + (" · 프로젝트 멘토링" if ko else " · Project Mentoring"), q["program"]+" · "+q["summary"], body)

        body = breadcrumb() + f'<div class="detail-hero"><h1>{labels["archive"]}</h1><p>{labels["intro"]}</p></div><div class="archive-list year-list">{"".join(rows)}</div>'
        body += f'<div class="detail-bottom"><a class="solid" href="{root}contact/">{labels["contact"]}</a></div>'
        page(archive, labels["seo_archive"], labels["intro"] + (" 한이음 ICT, 스마트해운물류, 오픈소스 등 프로젝트별 기술과 수행 내용을 살펴보세요." if ko else " Explore Hanium ICT, maritime logistics and open-source projects with their technical and mentoring records."), body)
        # A project archive link is added below the existing featured projects, without
        # replacing the existing education content or changing the homepage design.
        marker = '<div class="archive-list year-list">'
        assert marker in template
        link = f'<div class="lead-copy"><p><a href="{archive}">{labels["all"]} ({len(projects)}) →</a></p></div>\n'
        template_path.write_text(template.replace(marker, link + marker, 1), encoding="utf-8")
