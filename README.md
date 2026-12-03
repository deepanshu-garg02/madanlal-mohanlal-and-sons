# Madanlal Mohanlal & Sons — website

Website for **Madanlal Mohanlal & Sons** (मदनलाल मोहनलाल एण्ड सन्स), a wholesale iron & hardware merchant (est. 1973) in Bartan Bazar, Rampura, Kota.

Live: https://madanlal-mohanlal-and-sons.pages.dev (Cloudflare Pages project `madanlal-mohanlal-and-sons`).

Plain static HTML/CSS/JS with no framework and no build server, so it can be hosted on any static host (Cloudflare Pages, GitHub Pages, Netlify).

## Structure

```
index.html                  home page (generated)
products/index.html         catalogue with search + category filter (generated)
products/<slug>/index.html  one page per product (generated)
404.html                    not-found page (generated)
assets/css/styles.css       all styles; light/dark theme tokens at the top
assets/js/main.js           theme toggle, mobile menu, gallery, catalogue filter
assets/img/products/        refined product photos (WebP)
data/products.json          single source of truth: categories + products
tools/build.py              generates all HTML from products.json (stdlib only)
tools/process_images.py     refines raw shop photos into WebP (needs Pillow)
```

## Editing products

1. Edit `data/products.json` (add, remove or change a product).
2. If you added photos, run the image script against the raw photo folders:
   `python tools/process_images.py --docx-media <dir> --pdf-images <dir>`
   An image ref `"d:image12"` means `image12.*` from the docx folder; `"p:p53_0"` means `p53_0.*` from the PDF folder.
   A product with `"images": []` shows an illustration and a "Photo coming soon" label.
3. Rebuild the pages: `python tools/build.py`
4. If you changed CSS or JS, bump `ASSET_V` in `tools/build.py` so browsers load the new files.

Set `SITE_URL` in `tools/build.py` once the site has a live address. That adds canonical links, `sitemap.xml` and `robots.txt`.

## Preview locally

```
python3 -m http.server 8000
```
Then open http://localhost:8000.

## Deploy (Cloudflare Pages, direct upload)

Copy only the site files to a staging folder outside the repo, then deploy:

```
rm -rf /tmp/mmk-deploy && mkdir /tmp/mmk-deploy
cp -R index.html 404.html products assets _headers sitemap.xml robots.txt /tmp/mmk-deploy/
cd /tmp && npx wrangler pages deploy mmk-deploy --project-name madanlal-mohanlal-and-sons --branch main --commit-dirty=true
```

Don't pass `--force` and don't run `wrangler deploy`: the project already exists on Pages. If wrangler writes `wrangler.jsonc` or `.assetsignore` anywhere, delete them.
