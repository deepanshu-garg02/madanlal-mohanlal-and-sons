# Media & Image Pipeline

Product photos and the visiting card are stored as pre-optimized `.webp` files in `assets/img/` and generated via [tools/process_images.py](../tools/process_images.py).

## Output Naming & Dimensions

For every entry `i` (`1`-indexed) in a product's `"images"` array in [data/products.json](../data/products.json), the pipeline outputs two files in `assets/img/products/`:

1. `<slug>-<i>.webp` — Full gallery / OpenGraph image (longest side capped at `1400px`, WebP quality `80`, `method=6`).
2. `<slug>-<i>-sm.webp` — `640x480` (`4:3`) thumbnail used on homepage mosaic tiles, product cards, and gallery selector buttons (WebP quality `76`, `method=6`).

`tools/build.py` checks `len(p["images"])` and maps `1..n` directly to those filenames—there is no manifest mapping ref strings to output names at HTML build time.

## Source Reference Prefixes

`source_path()` in `tools/process_images.py` supports three reference prefixes:

| Prefix | Source Directory | CLI Flag / Location |
| --- | --- | --- |
| `d:<stem>` | Unzipped `word/media` folder from `items-MMK.docx` | `--docx-media <dir>` |
| `p:<stem>` | Extracted JPEG folder from `items2-MMK.pdf` | `--pdf-images <dir>` |
| `pics:<relpath>` | Local `pics/` folder (when supplied on disk; not stored in Git) | `ROOT / "pics"` |
| `wa:<filename>` | Local WhatsApp export folder (ignored in `.gitignore`) | `--wa-dir <dir>` |

> **Important:** None of the raw source directories (`docx`, `pdf`, or `pics/`) are committed in the repository. `tools/process_images.py` skips `d:` / `p:` entries when `--docx-media` / `--pdf-images` are omitted, **but raises `FileNotFoundError` for `pics:` entries if `pics/` is absent from disk**. `tools/build.py` does not touch raw source folders and runs cleanly using only the already-exported `.webp` files in `assets/img/products/`.

## Image Processing Behavior (`refine`)

- **Studio white-backdrop shots (`is_white_studio`):** Detected when all four corner pixels have minimum RGB `>= 245`. Skips aggressive `autocontrast`/brightness lifting to keep `#ffffff` backgrounds clean, applies subtle `UnsharpMask(radius=1.2, percent=50, threshold=3)`, and pads to `4:3` (`pad_to_4_3`) on white before exporting both full and `-sm` images so wide or square items are never clipped.
- **Shop phone photos:** Applies `exif_transpose`, `ImageOps.autocontrast(cutoff=0.8, preserve_tone=True)`, automatic brightness lift when mean luminance `< 110`, `Color(1.08)`, `UnsharpMask(radius=1.6, percent=70, threshold=3)`, and `ImageOps.fit` (`640x480`, centered) for `-sm`.
- **Visiting card (`assets/img/visiting-card.webp`):** Straightened via `Image.QUAD` transform to `1050x600`, enhanced, and the two printed phone number regions (`(28, 78, 272, 124)` and `(672, 82, 936, 128)`) are pixelated/blurred to keep WhatsApp as the sole public number.

## Reordering or Replacing Existing Photos

Because the original `docx`/`pdf` raw folders are not committed in Git, if you insert a `pics:` image at index `1` of a product that already has `d:` or `p:` images:

1. Shift the existing `assets/img/products/<slug>-<n>.webp` and `-sm.webp` files up first so you do not overwrite or orphan older shop photos.
2. Update `"images"` order in [data/products.json](../data/products.json).
3. Run `python tools/process_images.py` (requires `pillow`).
4. Visually inspect both full and `-sm` WebPs, then run `python tools/build.py` and `python tools/validate_seo.py`.

## Local Raw Media & `.gitignore`

[.gitignore](../.gitignore) ignores `company-brand-kit/` (as well as `.venv/`, `.wrangler/`, and Python caches), keeping local raw brand/photo kits out of Git and Cloudflare Pages deployment. If you temporarily place raw photos in a new folder such as `pics/` or `reference/`, add that folder to [.gitignore](../.gitignore) (or use `company-brand-kit/`) so unoptimized files are never pushed or publicly hosted.
