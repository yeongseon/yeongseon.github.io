# yeongseon.github.io

Root site for **https://yeongseon.dev** — served via GitHub Pages.

- Central site source: `docs/`, configured by `mkdocs.yml`
- Custom domain file: `docs/CNAME` (`yeongseon.dev`)

## Deployment

GitHub Pages deploys through [the Deploy site workflow](.github/workflows/deploy.yml),
triggered by pushes to `main` or a manual workflow dispatch:

1. Build the central site with MkDocs.
2. Run [`scripts/stage-docs.sh`](scripts/stage-docs.sh) to build each project's
   documentation from its own repository and stage it under
   `site/azure-functions-python/<tool>/`.
3. Upload the assembled `site/` artifact and deploy it to GitHub Pages.

The published site is the workflow artifact, not the raw `main` branch root.
