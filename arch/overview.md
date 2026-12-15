# System Architecture Overview

**Madanlal Mohanlal & Sons** is a zero-framework, static multi-page website generated from structured JSON data and pre-processed WebP photography. There is no runtime backend, database, bundler, or Node.js dependency: Python standard-library scripts emit plain HTML/XML into the repository root, which Cloudflare Pages serves directly.

## Build & Deployment Pipeline

```mermaid
flowchart LR
    P["pics/ &amp; raw media"] -->|"tools/process_images.py (Pillow)"| IMG["assets/img/products/*.webp<br/>assets/img/visiting-card.webp"]
    PJ["data/products.json"] -->|"tools/build.py (stdlib)"| HTML["index.html, 404.html<br/>products/index.html<br/>products/&lt;slug&gt;/index.html"]
    FJ["data/faqs.json"] -->|"tools/build.py (stdlib)"| HTML
    SHOP["SHOP config in tools/build.py"] -->|"tools/build.py (stdlib)"| HTML
    HTML -->|"tools/build.py"| SEO["sitemap.xml &amp; robots.txt"]
    HTML -->|"tools/validate_seo.py"| VAL["SEO &amp; Parity Gate"]
    IMG --> VAL
    HTML & IMG & CSS["assets/css/styles.css"] & JS["assets/js/main.js"] -->|"Cloudflare Pages (repo root)"| LIVE["madanlal-mohanlal-and-sons.pages.dev"]
```

## Directory Responsibilities

| Path | Role | Runtime vs Build |
| --- | --- | --- |
| `data/products.json` | Single source of truth for categories, products, `alsoAvailable` chips, image refs, and `visitingCard` ref | Build input (`_redirects` -> `/`) |
| `data/faqs.json` | Single source of truth for buyer FAQs (rendered on `#faq` and embedded in `FAQPage` JSON-LD) | Build input (`_redirects` -> `/`) |
| `tools/process_images.py` | Refines raw shop/studio photos into full (`<=1400px`) and `4:3` card (`640x480`) WebPs | Build tool (requires Pillow) |
| `tools/build.py` | Generates all 36 HTML pages, `sitemap.xml`, and `robots.txt` from JSON + `SHOP` constants | Build tool (stdlib only) |
| `tools/validate_seo.py` | Parses generated HTML/XML/JSON-LD to verify links, headings, tags, and FAQ parity | Verification tool (stdlib only) |
| `assets/` | Static CSS (`styles.css`), JS (`main.js`), SVG favicon (`favicon.svg`), and WebP imagery | Served statically |
| `index.html`, `404.html`, `products/` | Generated static HTML output committed to `main` | Served statically |
| `_headers`, `_redirects` | Cloudflare Pages HTTP cache/security headers and non-site path redirects | Platform config |
| `pics/`, `company-brand-kit/` | Local reference assets excluded via `.gitignore` | Never committed or served |
| `docs/`, `arch/`, `AGENTS.md`, `CLAUDE.md` | Maintainer, architecture, and agent documentation (`_redirects` -> `/`) | Repo documentation |

## Key Architectural Decisions

1. **Build-time static generation over client-side rendering:**
   - Every product page (`products/<slug>/index.html`), catalogue card, FAQ, OpenGraph meta block, and JSON-LD graph is pre-rendered by `tools/build.py`.
   - Search engines and browsers with slow connections or disabled JavaScript receive complete bilingual English/Hindi content immediately.
2. **Clean slate `products/` regeneration:**
   - `tools/build.py` (`main()`) deletes and recreates `ROOT / "products"` on every run via `shutil.rmtree(prod_dir)` so removed slugs never leave stale pages behind.
3. **Repo root as Cloudflare Pages output directory:**
   - Cloudflare Pages deploys directly from `main` with no build step. Because all files in the root would otherwise be reachable over HTTP, `_redirects` sends non-site directories and repo files (`/tools/*`, `/data/*`, `/docs/*`, `/arch/*`, `/README.md`, `/AGENTS.md`, `/CLAUDE.md`, `/.gitignore`) to `/` with `301`.
4. **Progressive enhancement with zero external runtime dependencies:**
   - Only Google Fonts (`Archivo` and `Hind`) and the Google Maps iframe on `#visit` call external origins.
   - All icons (`ICON`), product fallback illustrations (`ILLUSTRATION`), and favicon (`assets/favicon.svg`) are inline or local SVGs.
5. **Dual-resolution WebP image convention:**
   - Cards and product gallery thumbnails load lightweight `-sm.webp` (`640x480` 4:3) assets; product main frames and OpenGraph metadata reference the full `.webp` asset.

## Related Architecture Docs

- [Frontend & Progressive Enhancement](frontend.md) — CSS tokens, responsive layout grid, theme switching, animations, and client-side JS modules.
- [SEO & Structured Data Architecture](seo-and-schema.md) — JSON-LD `@graph` wiring, canonicals, `404.html` path rewriting, and automated validation rules.
