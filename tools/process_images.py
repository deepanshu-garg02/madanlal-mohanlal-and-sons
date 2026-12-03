"""Refine the raw shop photos and export web-ready WebP images.

Usage:
    python tools/process_images.py --docx-media <dir> --pdf-images <dir>

  --docx-media  folder of images unzipped from items-MMK.docx (word/media)
  --pdf-images  folder of images extracted from items2-MMK.pdf (pNN_K.jpeg)

For every image listed in data/products.json it writes:
  assets/img/products/<slug>-<n>.webp      full view, longest side 1400px
  assets/img/products/<slug>-<n>-sm.webp   card crop, 4:3, 640x480

Requires Pillow (pip install pillow).
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "products"


def refine(im: Image.Image) -> Image.Image:
    im = ImageOps.exif_transpose(im).convert("RGB")
    # Lift dark, flat phone shots: stretch levels, then nudge brightness if still dim.
    im = ImageOps.autocontrast(im, cutoff=0.8, preserve_tone=True)
    lum = ImageStat.Stat(im.convert("L")).mean[0]
    if lum < 110:
        im = ImageEnhance.Brightness(im).enhance(min(1.25, 118 / max(lum, 1)))
    im = ImageEnhance.Color(im).enhance(1.08)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=3))
    return im


def source_path(ref: str, docx_dir: Path, pdf_dir: Path) -> Path:
    kind, name = ref.split(":", 1)
    base = docx_dir if kind == "d" else pdf_dir
    matches = sorted(base.glob(name + ".*"))
    if not matches:
        raise FileNotFoundError(f"{ref} not found in {base}")
    return matches[0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx-media", type=Path, required=True)
    ap.add_argument("--pdf-images", type=Path, required=True)
    args = ap.parse_args()

    data = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    for p in data["products"]:
        for i, ref in enumerate(p["images"], start=1):
            im = refine(Image.open(source_path(ref, args.docx_media, args.pdf_images)))
            full = im.copy()
            full.thumbnail((1400, 1400), Image.LANCZOS)
            full.save(OUT / f"{p['slug']}-{i}.webp", "WEBP", quality=80, method=6)
            card = ImageOps.fit(im, (640, 480), Image.LANCZOS, centering=(0.5, 0.5))
            card.save(OUT / f"{p['slug']}-{i}-sm.webp", "WEBP", quality=76, method=6)
            print(f"{p['slug']}-{i}  <- {ref}")

    # Visiting card: straighten the slightly skewed phone photo and crop away the table.
    if data.get("visitingCard"):
        im = ImageOps.exif_transpose(Image.open(source_path(data["visitingCard"], args.docx_media, args.pdf_images))).convert("RGB")
        # Card corners measured on the 728x465 source: upper-left, lower-left, lower-right, upper-right.
        quad = (0, 23, 2, 436, 727, 460, 727, 5)
        card = im.transform((1050, 600), Image.QUAD, quad, Image.BICUBIC)
        card = ImageOps.autocontrast(card, cutoff=0.5, preserve_tone=True)
        card = card.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
        # Blur the printed phone numbers (boxes are in the 1050x600 straightened card).
        for box in [(28, 78, 272, 124), (672, 82, 936, 128)]:
            region = card.crop(box)
            small = region.resize((max(1, region.width // 14), max(1, region.height // 14)), Image.BILINEAR)
            region = small.resize(region.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
            card.paste(region, box)
        card.save(ROOT / "assets" / "img" / "visiting-card.webp", "WEBP", quality=86, method=6)
        print("visiting-card  <-", data["visitingCard"])


if __name__ == "__main__":
    main()
