# Deployment, Caching & SEO Operations

## Cloudflare Pages Deployment

- **Project:** `madanlal-mohanlal-and-sons`
- **Live URL:** `https://madanlal-mohanlal-and-sons.pages.dev`
- **Deploy trigger:** Pushing to `main` on GitHub triggers an automatic Cloudflare Pages deployment with **no build command** and the **repository root as the output directory**.
- **Generated files in Git:** Because there is no remote build step, every update to `data/` or templates requires running `python tools/build.py` locally and committing the regenerated HTML, `sitemap.xml`, `robots.txt`, and `.webp` assets.

## HTTP Headers (`_headers`)

[_headers](../_headers) sets security and caching policies:

| Path Pattern | Policy |
| --- | --- |
| `/*` | `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin` |
| `/`, `/*.html`, `/products/*` | `Cache-Control: public, max-age=0, must-revalidate` (always fresh HTML) |
| `/assets/css/*`, `/assets/js/*` | `Cache-Control: public, max-age=31536000, immutable` |
| `/assets/img/*`, `/assets/video/*` | `Cache-Control: public, max-age=604800` (7 days) |

### Cache Busting CSS/JS (`ASSET_V`)

Because CSS and JS are cached as `immutable` for 1 year, whenever you edit [assets/css/styles.css](../assets/css/styles.css) or [assets/js/main.js](../assets/js/main.js), increment `ASSET_V` in [tools/build.py](../tools/build.py#L17) (currently `"13"`) before rebuilding. Also update `SITE_VERSION` (currently `"1.4.0"`) and [CHANGELOG.md](../CHANGELOG.md) when cutting a release.

### Replacing Existing `.webp` Filenames

Because `/assets/img/*` has a 7-day cache TTL (`max-age=604800`), replacing an existing image filename (such as `<slug>-1.webp`) in place may take up to 7 days for repeat visitors' browser caches to refresh unless a query string or new filename is used.

## Non-Site Redirects (`_redirects`)

Cloudflare Pages serves every tracked file in the repo root. [_redirects](../_redirects) sends non-public source/repo files to `/` with `301` (Pages `_redirects` ignores `404` status rules):

- `/tools/*` -> `/`
- `/data/*` -> `/`
- `/docs/*` -> `/`
- `/arch/*` -> `/`
- `/README.md`, `/CHANGELOG.md`, `/AGENTS.md`, `/CLAUDE.md`, `/.gitignore` -> `/`

Whenever you add a new top-level non-site folder or file that is tracked in Git, add a matching `301` rule to [_redirects](../_redirects).

## SEO Generation & Verification Workflow

1. Set `SITE_URL` in [tools/build.py](../tools/build.py#L18) (`https://madanlal-mohanlal-and-sons.pages.dev`) so `build.py` emits canonical `<link>` tags, OpenGraph URLs, `sitemap.xml`, and `robots.txt`.
2. After any change to `data/`, `assets/`, or `tools/build.py`, run:
   ```powershell
   python tools/build.py
   python tools/validate_seo.py
   ```
3. Confirm `validate_seo.py` exits `0` (`SEO check passed: 36 HTML pages, 35 sitemap URLs, 6 verified FAQs, 38 JSON-LD @id nodes.`).
