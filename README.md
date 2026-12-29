# yeongseon.github.io

Root site for **https://yeongseon.dev** — served via GitHub Pages.

- Central site source: `docs/`, configured by `mkdocs.yml`
- Custom domain file: `docs/CNAME` (`yeongseon.dev`)

## Deployment

GitHub Pages deploys through [the Deploy site workflow](.github/workflows/deploy.yml),
triggered by pushes to `main` or a manual workflow dispatch:

1. Build the central site with MkDocs.
2. Run [`scripts/stage-docs.sh`](scripts/stage-docs.sh) to build each public project's
   documentation from its own repository and stage it under
   `site/azure-functions-python/<tool>/`.
3. Upload the assembled `site/` artifact and deploy it to GitHub Pages.

The published site is the workflow artifact, not the raw `main` branch root.

## Local checks

```sh
python3 -m pip install -r requirements.txt
python3 scripts/lint_doc_links.py
mkdocs build --strict
```

The citation check scans `docs/**/*.md` for third-party GitHub source links
using known mutable refs such as `main` or `master`. Links owned by `yeongseon`
are exempt because they intentionally track project sources. Other refs are
accepted as potential tags, not proven immutable.

Run `python3 scripts/lint_doc_links.py --verify-refs` to additionally check
targets for HTTP 404 responses. Rate limits and network errors are reported as
`UNVERIFIED`, not successful checks. The read-only Documentation citations
workflow runs the static check on relevant pull requests and the network check
weekly or on manual dispatch; neither job deploys the site.

## Bilingual personal site

The approved English (`/`) and Korean (`/ko/`) pages live in `personal-site/`.
After MkDocs and the tool documentation are assembled, `scripts/stage-personal-site.py`
overlays the 12 personal pages, merges their canonical URLs into the central sitemap,
and keeps the existing documentation routes and sitemap index. Only the explicitly approved, redacted JPEGs
are staged; downloadable PDFs are constructed from those same images, without
an original text layer. Do not commit original award documents or private review materials.

## Web Analytics

Cloudflare Web Analytics uses **Automatic setup** for the proxied custom domain
`yeongseon.dev`. The edge injects the analytics beacon; the GitHub Pages build
must not inject a manual copy. Before changes to the proxy or analytics settings,
verify that exactly one beacon appears on the deployed homepage, Korean pages,
and representative documentation pages. If automatic installation is removed,
review the analytics setup before introducing a manual snippet.

## Retired practical guide route

The former `/azure-functions-python/practical-guide/` documentation is no longer
included in the public site. The build does not access its source repository or
republish its contents. A short bilingual, noindex notice remains at the legacy
root URL, and the site's 404 page directs old guide subpaths to that notice.
The retired guide is excluded from the sitemap index and IndexNow list; other
public documentation builds must still succeed normally.
Run the focused staging checks with
`python3 -m unittest discover -s scripts -p test_stage_retired_guide.py`.
