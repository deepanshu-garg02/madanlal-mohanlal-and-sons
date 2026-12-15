# Documentation Index

Maintainer and architecture documentation for the **Madanlal Mohanlal & Sons** wholesale iron & hardware website.

## Quick Commands

| Task | Command | Notes |
| --- | --- | --- |
| Process images from `pics/` | `python tools/process_images.py` | Requires Pillow (`pip install pillow`) |
| Process docx/pdf + `pics/` media | `python tools/process_images.py --docx-media <dir> --pdf-images <dir>` | Regenerates all product WebPs & visiting card |
| Rebuild HTML, sitemap & robots | `python tools/build.py` | Python 3 stdlib only; overwrites `products/` |
| Validate SEO, links & FAQ parity | `python tools/validate_seo.py` | Exits non-zero on any missing asset or schema mismatch |
| Preview locally | `python -m http.server 8000` | Open `http://localhost:8000` |

## Docs Map

- **[Content & Catalogue Guide](content-and-catalogue.md)** — Editing `data/products.json`, `data/faqs.json`, and `SHOP` settings in `tools/build.py`.
- **[Media & Image Pipeline](media-pipeline.md)** — Adding, refining, and inspecting product WebP images and the visiting card.
- **[Deployment & SEO Operations](deployment-and-seo.md)** — Cloudflare Pages publishing, `_headers`, `_redirects`, `ASSET_V` cache busting, and SEO checks.

## Architecture Docs

- **[System Architecture Overview](../arch/overview.md)**
- **[Frontend & Progressive Enhancement](../arch/frontend.md)**
- **[SEO & Structured Data](../arch/seo-and-schema.md)**
- **[Agent Guide](../AGENTS.md)** (and [CLAUDE.md](../CLAUDE.md))
