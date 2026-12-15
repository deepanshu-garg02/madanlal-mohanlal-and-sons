"""Validate generated HTML, JSON-LD graphs, FAQ parity, meta tags, and sitemap.

Usage:  python tools/validate_seo.py
Standard library only. Exits non-zero if any check fails.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://madanlal-mohanlal-and-sons.pages.dev"
PLACEHOLDER_RE = re.compile(
    r"\[(?:City|Phone Number|Your Shop Name|Opening Hours|State|PIN Code|Brand \d|Area \d|Full Address[^\]]*)\]"
    r"|XXXXXXXXXX|yourwebsite\.com|\{(?:whatsapp_display|products_in_stock|brands_list|hours_summary|address|plus_code)\}"
)


def norm(text: str) -> str:
    return " ".join(text.split())


class PageInspector(HTMLParser):
    """Extract SEO metadata, JSON-LD blocks, FAQ items, and local asset links."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.meta: dict[str, str] = {}
        self.canonical: str | None = None
        self.jsonld_raw: list[str] = []
        self.faqs: list[tuple[str, str]] = []
        self.assets: list[str] = []
        self.headings: list[tuple[int, str]] = []
        self.imgs: list[dict[str, str | None]] = []

        self._in_title = False
        self._in_jsonld = False
        self._jsonld_buf: list[str] = []
        self._in_faq_item = False
        self._faq_field: str | None = None
        self._faq_buf: list[str] = []
        self._faq_q: str | None = None
        self._heading_lvl: int | None = None
        self._heading_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            key = attr.get("name") or attr.get("property")
            val = attr.get("content")
            if key and val is not None:
                self.meta[key] = val
                if key in ("og:image", "twitter:image") and val.startswith(SITE_URL + "/"):
                    self.assets.append(val[len(SITE_URL) + 1:])
        elif tag == "link":
            rel = (attr.get("rel") or "").split()
            href = attr.get("href") or ""
            if "canonical" in rel:
                self.canonical = href
            if "stylesheet" in rel or "icon" in rel:
                self._record_asset(href)
        if tag in ("img", "script", "video", "source") and attr.get("src"):
            self._record_asset(attr["src"] or "")
        if tag == "video" and attr.get("poster"):
            self._record_asset(attr["poster"] or "")
        if tag == "button":
            for k in ("data-full", "data-video", "data-poster"):
                if attr.get(k):
                    self._record_asset(attr[k] or "")
        if tag == "img":
            self.imgs.append(attr)
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._heading_lvl = int(tag[1])
            self._heading_buf = []
        if tag == "script" and attr.get("type") == "application/ld+json":
            self._in_jsonld = True
            self._jsonld_buf = []
        elif tag == "article" and "faq-item" in (attr.get("class") or "").split():
            self._in_faq_item = True
            self._faq_q = None
        elif self._in_faq_item and tag in ("h3", "p"):
            self._faq_field = tag
            self._faq_buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        if self._heading_lvl is not None and tag == f"h{self._heading_lvl}":
            self.headings.append((self._heading_lvl, norm("".join(self._heading_buf))))
            self._heading_lvl = None
        if tag == "script" and self._in_jsonld:
            self._in_jsonld = False
            self.jsonld_raw.append("".join(self._jsonld_buf))
        elif self._in_faq_item and tag == self._faq_field:
            text = norm("".join(self._faq_buf))
            if tag == "h3":
                self._faq_q = text
            elif tag == "p" and self._faq_q is not None:
                self.faqs.append((self._faq_q, text))
                self._faq_q = None
            self._faq_field = None
        elif tag == "article" and self._in_faq_item:
            self._in_faq_item = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._heading_lvl is not None:
            self._heading_buf.append(data)
        if self._in_jsonld:
            self._jsonld_buf.append(data)
        elif self._faq_field:
            self._faq_buf.append(data)

    def _record_asset(self, raw: str) -> None:
        clean = raw.split("?", 1)[0].split("#", 1)[0]
        idx = clean.find("assets/")
        if idx != -1:
            self.assets.append(clean[idx:])


def collect_id_refs(obj: object, refs: list[str]) -> None:
    if isinstance(obj, dict):
        if set(obj.keys()) == {"@id"} and isinstance(obj["@id"], str):
            refs.append(obj["@id"])
        for val in obj.values():
            collect_id_refs(val, refs)
    elif isinstance(obj, list):
        for item in obj:
            collect_id_refs(item, refs)


def page_url_for(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return f"{SITE_URL}/"
    if rel.endswith("/index.html"):
        return f"{SITE_URL}/{rel[:-len('index.html')]}"
    return f"{SITE_URL}/{rel}"


def main() -> int:
    errors: list[str] = []

    products_data = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
    faqs_data = json.loads((ROOT / "data" / "faqs.json").read_text(encoding="utf-8"))

    # 1. Validate sitemap.xml and robots.txt
    sitemap_tree = ET.parse(ROOT / "sitemap.xml")
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sitemap_urls = [el.text or "" for el in sitemap_tree.findall("s:url/s:loc", ns)]

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if f"Sitemap: {SITE_URL}/sitemap.xml" not in robots:
        errors.append("robots.txt missing expected Sitemap directive")

    html_files = [ROOT / "index.html", ROOT / "products" / "index.html", ROOT / "404.html"]
    html_files += sorted((ROOT / "products").glob("*/index.html"))

    expected_urls = {f"{SITE_URL}/", f"{SITE_URL}/products/"} | {
        f"{SITE_URL}/products/{p['slug']}/" for p in products_data["products"]
    }
    if set(sitemap_urls) != expected_urls or len(sitemap_urls) != len(expected_urls):
        errors.append("sitemap.xml URLs do not match expected site pages 1-to-1")

    declared_ids: set[str] = set()
    parsed_pages: dict[Path, PageInspector] = {}
    all_jsonld_nodes: list[tuple[Path, dict]] = []

    for html_path in html_files:
        raw = html_path.read_text(encoding="utf-8")
        if PLACEHOLDER_RE.search(raw):
            errors.append(f"{html_path.relative_to(ROOT)}: contains unreplaced template placeholder")

        inspector = PageInspector()
        inspector.feed(raw)
        parsed_pages[html_path] = inspector

        for asset in inspector.assets:
            if not (ROOT / asset).is_file():
                errors.append(f"{html_path.relative_to(ROOT)}: missing asset {asset}")

        h1_count = sum(1 for lvl, _ in inspector.headings if lvl == 1)
        if h1_count != 1:
            errors.append(f"{html_path.relative_to(ROOT)}: expected 1 <h1>, found {h1_count}")
        prev_lvl = 0
        for lvl, heading_txt in inspector.headings:
            if prev_lvl and lvl > prev_lvl + 1:
                errors.append(f"{html_path.relative_to(ROOT)}: heading jump h{prev_lvl} -> h{lvl} ({heading_txt})")
            prev_lvl = lvl
        for img in inspector.imgs:
            if "alt" not in img:
                errors.append(f"{html_path.relative_to(ROOT)}: <img> missing alt attribute")

        if html_path.name == "404.html":
            if inspector.meta.get("robots") != "noindex":
                errors.append("404.html missing <meta name='robots' content='noindex'>")
            if inspector.canonical is not None:
                errors.append("404.html must not emit a canonical link")
            continue

        expected = page_url_for(html_path)
        title_text = inspector.title.strip()
        desc_text = inspector.meta.get("description", "")
        if not title_text:
            errors.append(f"{html_path.relative_to(ROOT)}: empty <title>")
        elif len(title_text) > 70:
            errors.append(f"{html_path.relative_to(ROOT)}: <title> too long ({len(title_text)} chars)")
        if not desc_text:
            errors.append(f"{html_path.relative_to(ROOT)}: missing meta description")
        elif len(desc_text) > 165:
            errors.append(f"{html_path.relative_to(ROOT)}: meta description too long ({len(desc_text)} chars)")
        if inspector.canonical != expected:
            errors.append(f"{html_path.relative_to(ROOT)}: canonical {inspector.canonical!r} != {expected!r}")
        for req_meta in ("og:title", "og:description", "og:url", "og:image", "og:site_name", "twitter:card"):
            if not inspector.meta.get(req_meta):
                errors.append(f"{html_path.relative_to(ROOT)}: missing {req_meta}")

        if not inspector.jsonld_raw:
            errors.append(f"{html_path.relative_to(ROOT)}: missing JSON-LD script")
            continue

        for raw_ld in inspector.jsonld_raw:
            try:
                doc = json.loads(raw_ld)
            except json.JSONDecodeError as exc:
                errors.append(f"{html_path.relative_to(ROOT)}: invalid JSON-LD ({exc})")
                continue
            if doc.get("@context") != "https://schema.org":
                errors.append(f"{html_path.relative_to(ROOT)}: unexpected JSON-LD @context")
            nodes = doc.get("@graph") if isinstance(doc.get("@graph"), list) else [doc]
            for node in nodes:
                all_jsonld_nodes.append((html_path, node))
                if isinstance(node.get("@id"), str):
                    declared_ids.add(node["@id"])
                if node.get("@type") == "Product" and not any(
                    k in node for k in ("offers", "review", "aggregateRating")
                ):
                    errors.append(f"{html_path.relative_to(ROOT)}: unpriced Product node triggers Google RRT error")

    # 2. Verify all @id references resolve cleanly
    for html_path, node in all_jsonld_nodes:
        refs: list[str] = []
        collect_id_refs(node, refs)
        for ref in refs:
            if ref not in declared_ids:
                errors.append(f"{html_path.relative_to(ROOT)}: unresolved JSON-LD @id reference {ref!r}")

    # 3. Homepage specific checks: WebSite + HardwareStore + FAQPage + exact DOM parity
    home = parsed_pages[ROOT / "index.html"]
    home_types: dict[str, dict] = {}
    for html_path, node in all_jsonld_nodes:
        if html_path == ROOT / "index.html" and isinstance(node.get("@type"), str):
            home_types[node["@type"]] = node

    for required_type in ("WebSite", "HardwareStore", "FAQPage"):
        if required_type not in home_types:
            errors.append(f"index.html: missing {required_type} in JSON-LD @graph")

    store = home_types.get("HardwareStore", {})
    for prop in ("address", "geo", "openingHoursSpecification", "areaServed", "contactPoint", "paymentAccepted", "currenciesAccepted", "hasOfferCatalog"):
        if not store.get(prop):
            errors.append(f"index.html HardwareStore missing {prop}")

    faq_node = home_types.get("FAQPage", {})
    entities = faq_node.get("mainEntity", [])
    if len(entities) != len(faqs_data) or len(home.faqs) != len(faqs_data):
        errors.append(
            f"FAQ count mismatch: data={len(faqs_data)}, DOM={len(home.faqs)}, JSON-LD={len(entities)}"
        )
    else:
        schema_pairs = [
            (norm(q.get("name", "")), norm(q.get("acceptedAnswer", {}).get("text", "")))
            for q in entities
        ]
        if schema_pairs != home.faqs:
            errors.append("index.html: visible #faq Q&A text does not match FAQPage JSON-LD verbatim")

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"SEO check passed: {len(html_files)} HTML pages, {len(sitemap_urls)} sitemap URLs, "
        f"{len(home.faqs)} verified FAQs, {len(declared_ids)} JSON-LD @id nodes."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
