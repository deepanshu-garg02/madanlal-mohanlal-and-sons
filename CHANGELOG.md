# Changelog

All notable website releases for **Madanlal Mohanlal & Sons** (`madanlal-mohanlal-and-sons.pages.dev`).

Versions are driven by `SITE_VERSION` in [tools/build.py](tools/build.py), displayed in the site footer, and tagged in Git.

## [1.4.0] — 2026-12-15

- Display `SITE_VERSION` (`v1.4.0`) inline with the copyright in the footer across all generated pages (`ASSET_V = "13"`).
- Add [CHANGELOG.md](CHANGELOG.md) (redirected `301 -> /` in [_redirects](_redirects)) and Git version tags (`v1.0.0`–`v1.3.0`) for all prior releases.

## [1.3.0] — 2026-12-15 (`2423b23`)

- Add shop photos across `gi-wire`, `black-wire`, `nut-bolts`, `cutting-wheels`, `welding-rods`, `padlocks`, `farming-tools`, `chains`, and `masonry-tools` (`ASSET_V = "11"`).
- Add silent product gallery video support (`assets/video/hammers-1.mp4` + poster) on the Hammers page, thumbnail play UI, `/assets/video/*` cache rule, and video asset validation.
- Update `tools/process_images.py` with white-studio padding and `pics:`/`wa:` source support; add `AGENTS.md`, `CLAUDE.md`, `docs/`, and `arch/`.

## [1.2.1] — 2026-12-12 (`d9a8ab7`)

- Exclude local `company-brand-kit/` raw media folder in `.gitignore`.

## [1.2.0] — 2026-12-12 (`2bbd025`)

- Add buyer FAQ section (`data/faqs.json`, CSS `v8`) with verbatim `FAQPage` parity (`ASSET_V = "10"`).
- Add Schema.org JSON-LD `@graph` markup (`WebSite`, `HardwareStore`, `CollectionPage`, `ItemPage`, `BreadcrumbList`), `sitemap.xml`, `robots.txt`, and `tools/validate_seo.py`.

## [1.1.0] — 2026-12-03 (`ba2093e`)

- Add progressive scroll animations and gallery crossfade (CSS `v6`) plus bilingual English/Hindi labels (CSS `v7`, `ASSET_V = "9"`).
- Update shop founding year (`1972`) and stock badge (`150+`), and prevent mobile browsers from force-darkening light surfaces (`color-scheme: only light`).

## [1.0.1] — 2026-12-03 (`9519f31`, includes `89d50da`)

- Configure `_redirects` (`301` -> `/`) to hide non-site repository files (`/tools/*`, `/data/*`, `/README.md`, `/.gitignore`) on Cloudflare Pages.

## [1.0.0] — 2026-12-03 (`5dea35d`)

- Initial launch of the static site (`ASSET_V = "5"`): home page, searchable/filterable catalogue, 33 product pages, `404.html`, wholesale ordering flow, visiting card (`v2`), live IST Kota clock (`v3`), and `श्री:` header (`v4`).
