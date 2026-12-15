# Content & Catalogue Guide

All site copy and product listings are compiled from three inputs: [data/products.json](../data/products.json), [data/faqs.json](../data/faqs.json), and the `SHOP` dictionary in [tools/build.py](../tools/build.py).

> **Important:** Never hand-edit `index.html`, `products/*.html`, `404.html`, `sitemap.xml`, or `robots.txt` directly—`python tools/build.py` overwrites all generated HTML/XML files and recreates `products/` from scratch.

## 1. `data/products.json` Schema

Top-level keys:

- `categories` (`8` items): Each object has `id`, `name`, `hi` (Hindi label), and `blurb`.
- `products` (`33` items): Each object has:
  - `slug`: URL slug under `/products/<slug>/` and image filename prefix `<slug>-<n>.webp`.
  - `name` & `hi`: English and Hindi product names. Keep `len(name) + len(hi) <= 47` characters so generated product `<title>` tags (`"<name> (<hi>) — Wholesale in Kota"`) stay within `tools/validate_seo.py`'s `70`-character limit.
  - `category`: Must match a category `id` in `categories` (`wire-nails`, `screws-fasteners`, `hand-tools`, `machines`, `welding-safety`, `door-fittings`, `farming`, `general-hardware`).
  - `featured`: Boolean (`24` currently `true`); featured items appear in `#regular` ("Our regular stock") on `index.html`.
  - `summary`: Short card and meta-description summary. Keep `len(summary) <= 119` characters so generated `<meta name="description">` tags (`"<summary> Wholesale in Kota · Madanlal Mohanlal & Sons."`) stay within `tools/validate_seo.py`'s `165`-character limit.
  - `description`: Longer product-page copy ("About this product").
  - `variants`: Bullet chips shown under "Sizes & types" and indexed in client-side `data-search`.
  - `uses`: Bullet points under "Commonly used for".
  - `images`: Ordered list of image references (`"d:<name>"`, `"p:<name>"`, `"pics:<relpath>"`, or `"wa:<filename>"`). `tools/build.py` generates `<img>` paths purely from the list length `1..len(images)` (`<slug>-1.webp`, `<slug>-2.webp`, ...).
  - `videos` (optional): List of video objects (`{"file": "<slug>-1.mp4", "poster": "<slug>-1-poster.webp", "label": "..."}`) stored in `assets/video/` and rendered as interactive thumbnails in the product gallery.
  - `icon` (optional): Fallback SVG key in `ILLUSTRATION` (`"screw"`, `"machine"`, or `"weld"`) shown when `images` is `[]` (currently used by `truss-head-screws` and `power-tools`).
- `alsoAvailable` (`27` strings): Rendered as chips in "Also available at the shop" on `index.html`.
- `visitingCard`: Image ref (`"p:p01_0"`) processed into `assets/img/visiting-card.webp`.

## 2. Homepage Hero Mosaic

`page_home()` in `tools/build.py` sets `mosaic_ids = ["gi-wire", "hammers", "chipboard-screws", "spanners"]`. Every slug in `mosaic_ids` must exist in `products` and have at least 1 image (`<slug>-1-sm.webp`).

## 3. `data/faqs.json` & Template Variables

`data/faqs.json` contains `6` FAQ objects (`id`, `question`, `answer`). Before rendering `#faq` and `FAQPage` JSON-LD, `resolve_faqs()` formats `{...}` placeholders against `SHOP`:

- `{products_in_stock}` (`150`)
- `{hours_summary}` (`Monday to Saturday, 11:00 AM to 8:20 PM`)
- `{address}` (`Bartan Bazar / Bahadur Bazar, Rampura, Kota, Rajasthan 324006`)
- `{plus_code}` (`5RMQ+HW Kota`)

## 4. `SHOP` Configuration (`tools/build.py`)

Edit `SHOP` in [tools/build.py](../tools/build.py) to update shop-wide facts:

- **Identity & Location:** `name`, `name_hi`, `tagline`, `tagline_hi`, `since` (`1972`), `street`, `city`, `state`, `pincode`, `plus_code`, `lat`, `lng`, `maps_place`.
- **Contact:** `people` (`["Arun Garg", "Pranshu Agrawal"]`), `whatsapp` (`917597078100`), `whatsapp_e164` (`+91-75970-78100`). Note: voice phone numbers are intentionally omitted across the site; WhatsApp is the only public contact channel.
- **Hours:** If opening hours change, update BOTH `SHOP["hours*"]` in `tools/build.py` **and** the IST open-status calculation in [assets/js/main.js](../assets/js/main.js#L124-L148) (`day !== 0 && mins >= 660 && mins < 1220`).
- **Trade Info:** `products_in_stock`, `area_served`, `payment_accepted`, `brands`.
