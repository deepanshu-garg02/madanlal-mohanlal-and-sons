# Frontend & Progressive Enhancement Architecture

The frontend consists of generated semantic HTML paired with one stylesheet ([assets/css/styles.css](../assets/css/styles.css)) and one vanilla IIFE script ([assets/js/main.js](../assets/js/main.js)), cache-busted via `ASSET_V` in [tools/build.py](../tools/build.py).

## Visual System & Theming

- **Typography:** Google Fonts `Archivo` (weights `600`, `700`, `800`) for headings (`--font-head`) and `Hind` (`400`, `500`, `600`) for English and Devanagari (`lang="hi"`) body copy (`--font-body`).
- **Colour tokens (`:root`):**
  - **Light mode (default):** warm off-white `--bg: #f7f4ef`, `--surface: #ffffff`, `--surface-2: #efe9df`, `--text: #1c1a17`, `--muted: #5e584f`, `--line: #e0d8cb`, `--accent: #c2410c`, `--wa: #128c4a`, `--steel: #2f3a46`.
  - **Dark mode (`@media (prefers-color-scheme: dark)` and `:root[data-theme="dark"]`):** `--bg: #13120f`, `--surface: #1c1a16`, `--surface-2: #24211c`, `--text: #f2ede5`, `--muted: #a8a094`, `--accent: #f97316`, `--wa: #25d366`.
- **Android forced-dark protection:** Sets `color-scheme: only light` on `:root` unless overridden by dark media query or `[data-theme="dark"]` so mobile browsers do not invert light surfaces.
- **No-flash theme bootstrap:** An inline `<script>` in `<head>` reads `localStorage.getItem("theme")` (`"light"` or `"dark"`), applies `data-theme`, and adds `document.documentElement.classList.add("js")` with a `3000ms` safety timeout that removes `.js` if `window.__mmkReady` has not been set.

## Page Layouts & Responsive Breakpoints

| Surface / Layout | Desktop Grid | Breakpoints |
| --- | --- | --- |
| `.hero-in` (Home hero + 2x2 `.mosaic`) | `1.05fr 1fr` | Stacks to `1fr` at `<=960px` |
| `.stats-in` (4 key facts strip) | `repeat(4, 1fr)` | `1fr 1fr` at `<=960px` |
| `.grid` (Product cards) | `repeat(auto-fill, minmax(250px, 1fr))` | `1fr 1fr` at `<=600px` (hides summary `<p>`), `1fr` at `<=360px` |
| `.buyers` / `.steps` | `repeat(4, 1fr)` / `repeat(3, 1fr)` | `.buyers` -> `1fr 1fr` at `<=960px`, both `1fr` at `<=600px` |
| `.product` (Gallery + info) | `1.1fr 1fr` with sticky `.gallery` (`top: 92px`) | `1fr` static gallery at `<=960px` |
| `.faq-grid` | `repeat(2, 1fr)` | `1fr` at `<=760px` |
| `.nav` header menu | Inline flex links | Collapsible drawer via `.menu-toggle` at `<=820px` |

### Image Presentation Rules

- **Product & mosaic cards (`.card-media`, `.mosaic a`, `.thumb`):** Fixed `aspect-ratio: 4 / 3` with `object-fit: cover` using `-sm.webp` (`640x480`).
- **Product detail stage (`.frame`):** Fixed `aspect-ratio: 4 / 3` with `object-fit: contain` using full-resolution `.webp` assets so portrait (`375x500`) and landscape (`1400x...`) shop photos never clip on detail pages.
- **Illustration fallback (`.illus`):** Diagonal stripe placeholder with inline SVG (`screw`, `machine`, or `weld`) and `"Photo coming soon"` caption when `p["images"]` is empty.

## Client-Side Behavior (`assets/js/main.js`)

1. **Theme toggle (`.theme-toggle`):** Cycles light/dark theme, updates `localStorage` and `<meta name="theme-color">`, and animates a circular `document.startViewTransition` clip-path reveal from the clicked button when supported.
2. **Mobile navigation (`.menu-toggle`, `#nav`):** Toggles `.open` and updates `aria-expanded`, closing automatically when a nav link is clicked.
3. **Product gallery (`.thumb`, `#main-img`):** Crossfades `#main-img` (`180ms` `.swap` transition) to `data-full` and updates `alt` and `aria-pressed` states.
4. **Catalogue search & category filters (`#catalogue`, `#q`, `.filter`):**
   - Reads initial `?q=` query string and `#<category>` hash.
   - Filters `.card` elements client-side against `data-cat` and lowercased `data-search` (which indexes English name, Hindi name, summary, and variants).
   - Syncs category filter changes back into `location.hash` via `history.replaceState` and handles `hashchange`.
5. **Live Kota shop clock & open/closed status (`[data-open-status]`, `[data-clock-time]`, `[data-clock-date]`, `.hours tr[data-day]`):**
   - Computes IST (`Date.now() + 330 * 60000`) via UTC getters so the visitor's local timezone does not affect shop status.
   - Marks **Open now** (`is-open`) on Monday–Saturday (`day !== 0`) between `11:00` (`660` mins) and `20:20` (`1220` mins), and highlights `.hours tr.today` using `(day + 6) % 7` (matching `0 = Monday ... 6 = Sunday` in `tools/build.py`) while ticking every second.
6. **Progressive animations, anchors & DOM contract:**
   - Homepage section anchors (`#regular`, `#wholesale`, `#about`, `#card`, `#visit`, `#faq`) and footer `[data-year]` are wired into navigation and `404.html` anchor rewrites.
   - Header `.scrolled` state, image `.loading` shimmer -> `.loaded` fade, `IntersectionObserver` scroll reveals (`REVEAL` selectors), stats count-up animation, and pointer-driven 3D tilt on `.vcard-figure`.
   - All motion/transitions collapse gracefully when `prefers-reduced-motion: reduce` is enabled or if JavaScript fails to set `window.__mmkReady = true`.
