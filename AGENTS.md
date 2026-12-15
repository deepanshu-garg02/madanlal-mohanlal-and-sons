# AGENTS.md — Madanlal Mohanlal & Sons Website

Complete engineering and operational reference for AI coding agents working in this repository.

## 1. Project Identity & Business Context

- **Business:** Madanlal Mohanlal & Sons (`मदनलाल मोहनलाल एण्ड सन्स`) — Wholesale Iron & Hardware Merchant (`आयरन एवं हार्डवेयर मर्चेन्ट`), established **1972**.
- **Location:** Bartan Bazar / Bahadur Bazar, Rampura, Kota, Rajasthan 324006 (`Plus Code: 5RMQ+HW Kota`, coordinates `25.1839445, 75.8397811`).
- **Service Area:** Kota, Bundi, Baran, Jhalawar (Hadoti region, Rajasthan).
- **Contacts:** Arun Garg, Pranshu Agrawal.
- **Public Contact Channel (Strict Invariant):** **WhatsApp only** (`+91-75970-78100` / `https://wa.me/917597078100`). Do **not** publish voice phone numbers in copy or JSON-LD; the printed numbers on `assets/img/visiting-card.webp` are intentionally blurred by `tools/process_images.py`.
- **Shop Hours:** Monday–Saturday, `11:00 AM – 8:20 PM` IST (`Mo-Sa 11:00-20:20`); Sunday closed.
- **Catalogue Scale:** Homepage stats strip advertises `150+` products in stock; the website highlights `33` main wholesale lines across `8` categories plus `27` additional `alsoAvailable` chips.
- **Pricing Rule (Strict Invariant):** Wholesale iron and hardware rates move daily, so **no prices are published** on the site. Product detail pages use Schema.org `ItemPage` (never an unpriced `Product` node, which triggers Google Rich Results Test errors and fails `tools/validate_seo.py`).
- **Live Hosting:** `https://madanlal-mohanlal-and-sons.pages.dev` (Cloudflare Pages project `madanlal-mohanlal-and-sons`).

## 2. Repository Structure

```text
index.html                  Generated home page (do not edit directly)
products/index.html         Generated catalogue page with search & category filters
products/<slug>/index.html  Generated product pages (33 slugs; recreated on every build)
404.html                    Generated not-found page (noindex, root-absolute asset URLs)
sitemap.xml                 Generated XML sitemap (35 URLs; excludes 404.html)
robots.txt                  Generated robots directive pointing to sitemap.xml
_headers                    Cloudflare Pages HTTP cache & security headers
_redirects                  Cloudflare Pages 301 redirects for non-site repo files
.gitignore                  Excludes OS/Python artifacts, .venv/, Wrangler files, and company-brand-kit/
README.md                   Short repository overview
CHANGELOG.md                Release history & version mapping (redirected 301 -> / in production)
AGENTS.md                   Comprehensive AI agent reference (redirected 301 -> / in production)
CLAUDE.md                   Claude Code entrypoint importing @AGENTS.md (redirected 301 -> / in production)

data/
  products.json             Single source of truth: 8 categories, 33 products, 27 alsoAvailable, visitingCard
  faqs.json                 Single source of truth: 6 buyer FAQs (DOM + FAQPage JSON-LD)

tools/
  build.py                  Static site generator (Python stdlib only)
  process_images.py         Image refiner & WebP exporter (requires Pillow + local raw media folders)
  validate_seo.py           HTML/JSON-LD/FAQ/asset/sitemap validator (Python stdlib only)

assets/
  favicon.svg               Hexagon "MM" favicon (#c2410c)
  css/styles.css            All styling, light/dark tokens, responsive grids, progressive animations
  js/main.js                Theme toggle, mobile nav, gallery crossfade, catalogue filter, live IST clock, animations
  img/visiting-card.webp    Straightened visiting card (1050x600) with phone numbers blurred
  img/products/*.webp       Pre-processed full (<=1400px) & -sm (640x480) product WebPs
  video/*.mp4, *.webp       Product gallery videos (audio stripped) & poster thumbnails

docs/                       Maintainer guides (redirected 301 -> / in production)
arch/                       Architecture & design specs (redirected 301 -> / in production)
```

### Catalogue & Section Map

- **Category IDs (`8`):** `wire-nails`, `screws-fasteners`, `hand-tools`, `machines`, `welding-safety`, `door-fittings`, `farming`, `general-hardware`.
- **Products (`33` total, `24` `featured`):** `31` have pre-processed WebP photos; `2` (`truss-head-screws` with `"icon": "screw"`, `power-tools` with `"icon": "machine"`) have `"images": []` and render inline SVG fallbacks.
- **Homepage anchor IDs:** `#regular`, `#wholesale`, `#about`, `#card`, `#visit`, `#faq` (plus category deep links `products/#<category-id>` and search `products/?q=<term>`).

## 3. Essential Commands

- **Rebuild all HTML, sitemap & robots (stdlib Python 3.12+):**
  ```powershell
  python tools/build.py
  ```
- **Validate SEO, JSON-LD, links, accessibility & FAQ parity:**
  ```powershell
  python tools/validate_seo.py
  ```
- **Process local `pics/` images into `.webp` + `-sm.webp` (only when a local `pics/` folder is supplied; requires `pillow`):**
  ```powershell
  python tools/process_images.py
  ```
- **Process original `docx`/`pdf` + `pics/` sources (when raw media folders are supplied):**
  ```powershell
  python tools/process_images.py --docx-media <dir> --pdf-images <dir>
  ```
- **Preview locally:**
  ```powershell
  python -m http.server 8000
  ```

## 4. Source-of-Truth & Editing Rules

1. **Never edit generated HTML/XML manually:** Always edit `data/products.json`, `data/faqs.json`, `tools/build.py`, `assets/css/styles.css`, or `assets/js/main.js`, then run `python tools/build.py` and `python tools/validate_seo.py`.
2. **`products/` is wiped on every build:** `tools/build.py` calls `shutil.rmtree(ROOT / "products")` before writing pages. Never put hand-authored assets inside `products/`.
3. **Cache busting (`ASSET_V`) & release version (`SITE_VERSION`):** `_headers` serves `/assets/css/*` and `/assets/js/*` with `Cache-Control: public, max-age=31536000, immutable`. Whenever you edit `assets/css/styles.css` or `assets/js/main.js`, bump `ASSET_V` in `tools/build.py` (currently `"13"`) before running `build.py`; update `SITE_VERSION` (currently `"1.4.0"`) and `CHANGELOG.md` for releases.
4. **Shop hours synchronization:** Opening hours appear in `SHOP` inside `tools/build.py` **and** are evaluated client-side in IST (`UTC+5:30`) inside `assets/js/main.js` (`day !== 0 && mins >= 660 && mins < 1220`). Update both if shop timings change.
5. **Hero mosaic invariant:** `page_home()` uses `mosaic_ids = ["gi-wire", "hammers", "chipboard-screws", "spanners"]`. Every slug in `mosaic_ids` must remain present in `data/products.json` with at least one image.
6. **Product images & raw source provenance:**
   - `tools/build.py` constructs `<slug>-<i>.webp` and `<slug>-<i>-sm.webp` from `1..len(p["images"])` without reading the raw source folders.
   - `data/products.json` records image provenance refs (`d:<stem>`, `p:<stem>`, `pics:<relpath>`), while the raw `docx`, `pdf`, and `pics/` source files are **not** stored in Git (their processed `.webp` outputs are already committed under `assets/img/products/`).
   - Running `tools/process_images.py` will raise `FileNotFoundError` for `pics:` entries unless a matching `pics/` folder is present on disk (or for `d:`/`p:` entries when `--docx-media`/`--pdf-images` point to missing files).
   - Studio white-background images (`is_white_studio`, corners `>= 245`) are lightly sharpened and padded to `4:3` on `#ffffff` (`pad_to_4_3`) so subjects are never clipped in cards.
   - If you insert a new image ahead of existing `d:`/`p:` entries in a product's `"images"` array without the raw source folders, rename the existing `.webp` / `-sm.webp` files up first so you do not overwrite them.
   - Products with `"images": []` (`truss-head-screws`, `power-tools`) render an inline SVG fallback selected by `"icon"` (`"screw"`, `"machine"`, or `"weld"`).
7. **SEO Length Budgets & DOM/JS Hooks:**
   - `tools/validate_seo.py` enforces `<title> <= 70` chars (`len(name) + len(hi) <= 47` for product pages) and `<meta name="description"> <= 165` chars (`len(summary) <= 119`).
   - Do not remove or rename IDs/classes/data attributes wired to `assets/js/main.js` (`.theme-toggle`, `.menu-toggle`, `#nav`, `#main-img`, `.thumb`, `#catalogue`, `#q`, `#empty`, `.filter`, `.card[data-cat][data-search]`, `[data-open-status]`, `[data-clock-time]`, `[data-clock-date]`, `.hours tr[data-day]`, `[data-year]`, `.vcard-figure`).
8. **Bilingual UI & Accessibility:**
   - Keep English and Hindi (`lang="hi"`) labels consistent across `data/products.json`, `SHOP`, and `tools/build.py`.
   - Maintain a single `<h1>` per page, sequential heading levels (`h1 -> h2 -> h3`), and `alt` text on all `<img>` tags (`validate_seo.py` enforces all three).
9. **Cloudflare Pages root deployment & `_redirects`:**
   - Cloudflare Pages deploys directly from `main` with **no build command** and the **repo root as output directory**.
   - Any non-public file or folder tracked in Git must have a `301` rule to `/` in `_redirects` (Cloudflare Pages `_redirects` ignores `404` status rules).
   - Never commit private raw media folders (`company-brand-kit/` is already in `.gitignore`; add any temporary `pics/` or `reference/` folder to `.gitignore` before putting files in it).
   - Pushing to `main` publishes immediately to production—do **not** commit or push unless explicitly instructed.

## 5. Verification Checklist Before Finishing Any Change

1. Run `python tools/build.py` (expect `Built home, catalogue, <N> product pages, 404.`).
2. Run `python tools/validate_seo.py` (expect exit `0`, zero errors across all HTML pages, `sitemap.xml`, `robots.txt`, assets, and FAQ parity).
3. If images changed, visually inspect both `<slug>-<i>.webp` and `<slug>-<i>-sm.webp` and test over `python -m http.server`.
4. Confirm `_redirects` covers any new top-level non-site files/directories.

## 6. Further Documentation

- Maintainer docs: [docs/README.md](docs/README.md), [docs/content-and-catalogue.md](docs/content-and-catalogue.md), [docs/media-pipeline.md](docs/media-pipeline.md), [docs/deployment-and-seo.md](docs/deployment-and-seo.md)
- Architecture docs: [arch/overview.md](arch/overview.md), [arch/frontend.md](arch/frontend.md), [arch/seo-and-schema.md](arch/seo-and-schema.md)
