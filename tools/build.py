"""Generate the static site from data/products.json.

Usage:  python tools/build.py
Writes index.html, products/index.html, products/<slug>/index.html, 404.html,
and sitemap.xml/robots.txt (when SITE_URL is set). Standard library only.
"""
import json
import shutil
from datetime import date
from html import escape as e
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
FAQS_RAW = json.loads((ROOT / "data" / "faqs.json").read_text(encoding="utf-8"))
ASSET_V = "13"  # bump when CSS/JS change so browsers fetch fresh copies
SITE_VERSION = "1.4.0"  # shown in the footer and tracked in CHANGELOG.md
SITE_URL = "https://madanlal-mohanlal-and-sons.pages.dev"  # enables sitemap + canonical

SHOP = {
    "name": "Madanlal Mohanlal & Sons",
    "name_hi": "मदनलाल मोहनलाल एण्ड सन्स",
    "tagline": "Wholesale Iron & Hardware Merchant",
    "tagline_hi": "आयरन एवं हार्डवेयर मर्चेन्ट",
    "since": 1972,
    "products_in_stock": 150,  # shown in the stats strip (the website lists only the main lines)
    "street": "Bartan Bazar / Bahadur Bazar, Rampura",
    "city": "Kota",
    "state": "Rajasthan",
    "pincode": "324006",
    "address": "Bartan Bazar / Bahadur Bazar, Rampura, Kota, Rajasthan 324006",
    "address_hi": "बर्तन बाजार / बहादुर बाजार, रामपुरा, कोटा, राजस्थान 324006",
    "plus_code": "5RMQ+HW Kota",
    # Phone numbers are intentionally not shown; the only public contact is WhatsApp.
    "people": ["Arun Garg", "Pranshu Agrawal"],
    "whatsapp": "917597078100",
    "whatsapp_e164": "+91-75970-78100",
    # Opening hours (IST). Sunday closed.
    "hours_text": "Mon – Sat: 11:00 AM – 8:20 PM · Sunday closed",
    "hours_summary": "Monday to Saturday, 11:00 AM to 8:20 PM",
    "hours_text_hi": "सोम – शनि: सुबह 11:00 – रात 8:20 · रविवार बंद",
    "days_hi": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"],
    "hours": [("Monday", "11:00 AM – 8:20 PM"), ("Tuesday", "11:00 AM – 8:20 PM"), ("Wednesday", "11:00 AM – 8:20 PM"),
              ("Thursday", "11:00 AM – 8:20 PM"), ("Friday", "11:00 AM – 8:20 PM"), ("Saturday", "11:00 AM – 8:20 PM"),
              ("Sunday", "Closed")],
    "lat": 25.1839445,
    "lng": 75.8397811,
    "area_served": ["Kota", "Bundi", "Baran", "Jhalawar"],
    "payment_accepted": "Cash, UPI, Bank Transfer (NEFT/IMPS/RTGS), Credit Card, Debit Card",
    "brands": ["Sudhir", "SARR", "Matrix", "Yorker", "Sania", "Omex", "Arun", "Swaroop", "Pioneer", "Nemani"],
    "maps_place": "https://www.google.com/maps/place/Madan+Lal+Mohan+Lal+And+Sons/@25.1839445,75.8372008,17z/data=!3m1!4b1!4m6!3m5!1s0x396f9b3c92d9c133:0x8a2879d8fdb745a5!8m2!3d25.1839445!4d75.8397811!16s%2Fg%2F11c75_hw_m",
}
DIRECTIONS = f"https://www.google.com/maps/dir/?api=1&destination={SHOP['lat']},{SHOP['lng']}"
MAP_EMBED = (
    "https://maps.google.com/maps?q=" + quote("Madan Lal Mohan Lal And Sons, Rampura, Kota")
    + f"&ll={SHOP['lat']},{SHOP['lng']}&z=17&output=embed"
)
CATS = {c["id"]: c for c in DATA["categories"]}
PRODUCTS = DATA["products"]

# ---------------------------------------------------------------- icons
ICON = {
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    "wa": '<path d="M3 21l1.6-4.7A8.5 8.5 0 1 1 8 19.6L3 21z"/><path d="M9 9.5c.3 1.6 1.9 3.6 4 4.5l1.2-1.1 1.8.8c-.2 1-1 1.8-2 1.8-3.3-.3-6-3-6.3-6.3 0-1 .8-1.8 1.8-2l.8 1.8L9 9.5z"/>',
    "pin": '<path d="M12 22s7-6.1 7-12a7 7 0 1 0-14 0c0 5.9 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "back": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "nav": '<path d="M3 11l18-8-8 18-2-8-8-2z"/>',
    "truck": '<path d="M3 6h11v10H3zM14 10h4l3 3v3h-7z"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17.5" cy="17.5" r="1.8"/>',
    "box": '<path d="M21 8l-9-5-9 5 9 5 9-5zM3 8v8l9 5 9-5V8M12 13v8"/>',
    "tag": '<path d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "store": '<path d="M3 9l1.5-5h15L21 9M3 9v11h18V9M3 9h18M9 20v-6h6v6"/>',
    "hard-hat": '<path d="M3 17h18M5 17a7 7 0 0 1 14 0M10 10V6h4v4"/>',
    "flame": '<path d="M12 22a7 7 0 0 0 7-7c0-4-3-6-4-10-2 2-3 4-3 6-1-1-2-2-2-4-3 3-5 6-5 8a7 7 0 0 0 7 7z"/>',
    "saw": '<path d="M3 14l11-11 7 7-11 11H3v-7zM7 14l3 3M10 11l3 3M13 8l3 3"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>',
    "download": '<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>',
    "play": '<path d="M8 5.5v13l11-6.5z" fill="currentColor"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.6a3.5 3.5 0 0 1 0 6.8M18.5 20a6.5 6.5 0 0 0-3-5.5"/>',
}


def icon(name, cls="ic"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[name]}</svg>')


# Illustrations for items we have no shop photo of yet.
ILLUSTRATION = {
    "screw": '<g fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M70 60h100a10 10 0 0 1 0 20H70a10 10 0 0 1 0-20z"/><path d="M100 82v86l20 22 20-22V82"/><path d="M100 98l40-8M100 116l40-8M100 134l40-8M100 152l36-7"/><path d="M110 70h20M120 62v16"/></g>',
    "machine": '<g fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><rect x="40" y="80" width="110" height="44" rx="14"/><path d="M150 92h22a8 8 0 0 1 8 8v4a8 8 0 0 1-8 8h-22"/><circle cx="198" cy="102" r="30"/><circle cx="198" cy="102" r="6"/><path d="M60 124v26M130 124v26M52 150h86"/><path d="M60 92h50M60 102h30"/></g>',
    "weld": '<g fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M60 170L150 60"/><path d="M146 55l14 10"/><path d="M40 182h150"/><path d="M60 170l-10 12"/></g><g fill="currentColor"><circle cx="70" cy="150" r="4"/><circle cx="88" cy="160" r="3"/><circle cx="52" cy="148" r="3"/><circle cx="78" cy="138" r="2.5"/></g>',
}


def illustration(kind, label):
    return (f'<div class="illus" role="img" aria-label="{e(label)} illustration">'
            f'<svg viewBox="0 0 240 220">{ILLUSTRATION[kind]}</svg>'
            f'<span>Photo coming soon</span></div>')


# ---------------------------------------------------------------- helpers
def img_base(p, i, depth, small=False):
    return f"{'../' * depth}assets/img/products/{p['slug']}-{i}{'-sm' if small else ''}.webp"


def video_base(filename, depth):
    return f"{'../' * depth}assets/video/{filename}"


def wa_link(text):
    return f"https://wa.me/{SHOP['whatsapp']}?text={quote(text)}"


def bi(en, hi):
    """Two-line English + Hindi label, used inside buttons and small headings."""
    return f'<span class="bi"><span>{en}</span><small lang="hi">{hi}</small></span>'


def hi_line(text, cls="h-hi"):
    return f'<p class="{cls}" lang="hi">{text}</p>'


def product_card(p, depth):
    href = f"{'../' * depth}products/{p['slug']}/"
    if p["images"]:
        media = f'<img src="{img_base(p, 1, depth, True)}" alt="{e(p["name"])}" loading="lazy" decoding="async" width="640" height="480">'
    else:
        media = illustration(p.get("icon", "screw"), p["name"])
    cat = CATS[p["category"]]
    return f'''<a class="card" href="{href}" data-cat="{cat["id"]}" data-search="{e((p["name"] + " " + p["hi"] + " " + p["summary"] + " " + " ".join(p["variants"])).lower())}">
  <div class="card-media">{media}</div>
  <div class="card-body">
    <span class="tag">{e(cat["name"])}</span>
    <h3>{e(p["name"])} <span class="hi" lang="hi">{e(p["hi"])}</span></h3>
    <p>{e(p["summary"])}</p>
    <span class="more">View details {icon("arrow")}</span>
  </div>
</a>'''


def header(depth, active):
    up = "../" * depth
    links = [("home", "Home", f"{up}" or "./"), ("products", "Products", f"{up}products/"),
             ("wholesale", "Bulk orders", f"{up}#wholesale"), ("about", "About", f"{up}#about"),
             ("visit", "Visit us", f"{up}#visit"), ("faq", "FAQ", f"{up}#faq")]
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for k, t, h in links)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="stripe" aria-hidden="true"></div>
<div class="shri" lang="hi" aria-label="Shri">श्री:</div>
<header class="site-header">
  <div class="wrap header-in">
    <a class="brand" href="{up or './'}" aria-label="{e(SHOP['name'])}, home">
      <svg class="logo" viewBox="0 0 48 48" aria-hidden="true"><path d="M24 3l18.2 10.5v21L24 45 5.8 34.5v-21z" fill="var(--accent)"/><circle cx="24" cy="24" r="8.5" fill="var(--bg)"/><text x="24" y="28.2" text-anchor="middle" font-size="11" font-weight="800" fill="var(--accent)" font-family="Archivo, sans-serif">MM</text></svg>
      <span class="brand-text"><strong>{e(SHOP['name'])}</strong><small lang="hi">{e(SHOP['name_hi'])}</small></span>
    </a>
    <nav class="nav" id="nav" aria-label="Main">{nav}</nav>
    <div class="header-actions">
      <a class="btn btn-sm btn-wa call-top" href="{wa_link('Namaste, I want a wholesale quote for some hardware items.')}" target="_blank" rel="noopener" aria-label="Enquire on WhatsApp">{icon("wa")}<span>WhatsApp</span></a>
      <button class="icon-btn theme-toggle" type="button" aria-label="Switch colour theme" title="Light / dark">{icon("sun", "ic i-sun")}{icon("moon", "ic i-moon")}</button>
      <button class="icon-btn menu-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="nav">{icon("menu")}</button>
    </div>
  </div>
</header>'''


def footer(depth):
    up = "../" * depth
    cats = "".join(f'<li><a href="{up}products/#{c["id"]}">{e(c["name"])}</a></li>' for c in DATA["categories"])
    people = "".join(f'<li>{icon("users")}{e(n)}</li>' for n in SHOP["people"])
    return f'''<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <p class="f-brand">{e(SHOP['name'])}</p>
      <p class="hi" lang="hi">{e(SHOP['name_hi'])} · {e(SHOP['tagline_hi'])}</p>
      <p class="muted">{e(SHOP['tagline'])} since {SHOP['since']}.<br>{e(SHOP['address'])}.<br>{e(SHOP['hours_text'])}</p>
    </div>
    <div><h2 class="f-h">Products</h2><ul>{cats}</ul></div>
    <div><h2 class="f-h">Contact</h2><ul>{people}<li><a href="{wa_link('Namaste, I want a wholesale quote for some hardware items.')}" target="_blank" rel="noopener">{icon("wa")}Chat on WhatsApp</a></li><li><a href="{SHOP['maps_place']}" target="_blank" rel="noopener">{icon("pin")}Open in Google Maps</a></li></ul></div>
  </div>
  <div class="wrap f-clock-row">
    <div class="live-clock" aria-live="off">
      <span class="lc-dot" aria-hidden="true"></span>
      <span class="lc-label">{icon("clock")}Kota time</span>
      <time class="lc-time" data-clock-time>--:--:--</time>
      <span class="lc-date" data-clock-date></span>
      <span class="open-badge" data-open-status hidden></span>
    </div>
  </div>
  <div class="wrap f-bottom"><span>© <span data-year>2026</span> {e(SHOP['name'])}, Kota · Est. {SHOP['since']} · v{e(SITE_VERSION)}</span><span>Wholesale rates on bulk orders. Rates change daily.</span></div>
</footer>
<a class="wa-float" href="{wa_link('Namaste, I want a wholesale quote for some hardware items.')}" target="_blank" rel="noopener" aria-label="Enquire on WhatsApp">{icon("wa")}</a>'''


def layout(*, title, desc, body, depth, active, path, jsonld=None, og_image=None, canonical=True, noindex=False):
    up = "../" * depth
    base = f"{SITE_URL}/" if SITE_URL else ""
    page_url = f"{base}{path}" if base and canonical else ""
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    canonical_tag = f'<link rel="canonical" href="{page_url}">' if page_url else ""
    if noindex:
        social_tags = ""
    else:
        og_url = f'<meta property="og:url" content="{page_url}">' if page_url else ""
        og_img = f'<meta property="og:image" content="{base}{og_image}">' if base and og_image else ""
        tw_card = "summary_large_image" if base and og_image else "summary"
        tw_img = f'<meta name="twitter:image" content="{base}{og_image}">' if base and og_image else ""
        social_tags = "\n".join(x for x in [
            '<meta property="og:type" content="website">',
            f'<meta property="og:site_name" content="{e(SHOP["name"])}">',
            '<meta property="og:locale" content="en_IN">',
            og_url,
            f'<meta property="og:title" content="{e(title)}">',
            f'<meta property="og:description" content="{e(desc)}">',
            og_img,
            f'<meta name="twitter:card" content="{tw_card}">',
            f'<meta name="twitter:title" content="{e(title)}">',
            f'<meta name="twitter:description" content="{e(desc)}">',
            tw_img,
        ] if x)
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/")}</script>' if jsonld else ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#c2410c">
{social_tags}
{canonical_tag}
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<script>(function(){{var d=document.documentElement;try{{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")d.setAttribute("data-theme",t)}}catch(e){{}}d.classList.add("js");setTimeout(function(){{if(!window.__mmkReady)d.classList.remove("js")}},3000)}})();</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800&family=Hind:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{up}assets/css/styles.css?v={ASSET_V}">
{ld}
</head>
<body>
{header(depth, active)}
<main id="main">
{body}
</main>
{footer(depth)}
<script src="{up}assets/js/main.js?v={ASSET_V}" defer></script>
</body>
</html>
'''


def resolve_faqs():
    faqs = []
    for item in FAQS_RAW:
        q = item["question"].format(**SHOP).strip()
        a = item["answer"].format(**SHOP).strip()
        faqs.append({"id": item["id"], "question": q, "answer": a})
    return faqs


def schema_ids():
    base = f"{SITE_URL}/" if SITE_URL else ""
    return {"base": base, "website": f"{base}#website", "store": f"{base}#store", "faqpage": f"{base}#faqpage"}


def schema_breadcrumbs(crumbs):
    base = schema_ids()["base"]
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, **({"item": f"{base}{u}"} if base else {})}
            for i, (n, u) in enumerate(crumbs)
        ],
    }


def schema_website():
    ids = schema_ids()
    node = {
        "@type": "WebSite",
        "@id": ids["website"],
        "name": SHOP["name"],
        "alternateName": SHOP["name_hi"],
        "inLanguage": ["en-IN", "hi-IN"],
        "publisher": {"@id": ids["store"]},
    }
    if ids["base"]:
        node["url"] = ids["base"]
        node["potentialAction"] = {
            "@type": "SearchAction",
            "target": {
                "@type": "EntryPoint",
                "urlTemplate": f"{ids['base']}products/?q={{search_term_string}}",
            },
            "query-input": "required name=search_term_string",
        }
    return node


def schema_store():
    ids = schema_ids()
    base = ids["base"]
    store = {
        "@type": "HardwareStore",
        "@id": ids["store"],
        "name": SHOP["name"],
        "alternateName": SHOP["name_hi"],
        "foundingDate": str(SHOP["since"]),
        "description": (
            f"Wholesale iron and hardware merchant in {SHOP['street']}, {SHOP['city']}, since {SHOP['since']}, "
            "serving hardware retailers, contractors, builders, fabricators, and carpenters across Kota and Hadoti."
        ),
        "address": {
            "@type": "PostalAddress",
            "streetAddress": SHOP["street"],
            "addressLocality": SHOP["city"],
            "addressRegion": SHOP["state"],
            "postalCode": SHOP["pincode"],
            "addressCountry": "IN",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": SHOP["lat"], "longitude": SHOP["lng"]},
        "openingHours": "Mo-Sa 11:00-20:20",
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
            "opens": "11:00",
            "closes": "20:20",
        }],
        "contactPoint": [{
            "@type": "ContactPoint",
            "contactType": "Wholesale quotes on WhatsApp",
            "telephone": SHOP["whatsapp_e164"],
            "url": f"https://wa.me/{SHOP['whatsapp']}",
            "availableLanguage": ["English", "Hindi"],
        }],
        "areaServed": (
            [{"@type": "City", "name": c} for c in SHOP["area_served"]]
            + [{"@type": "AdministrativeArea", "name": "Hadoti, Rajasthan"}]
        ),
        "paymentAccepted": SHOP["payment_accepted"],
        "currenciesAccepted": "INR",
        "knowsAbout": [c["name"] for c in DATA["categories"]] + SHOP["brands"],
        "hasMap": SHOP["maps_place"],
        "image": f"{base}assets/img/visiting-card.webp" if base else "assets/img/visiting-card.webp",
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Wholesale Iron & Hardware Catalogue",
            **({"url": f"{base}products/"} if base else {}),
            "itemListElement": [
                {
                    "@type": "OfferCatalog",
                    "name": c["name"],
                    "description": c["blurb"],
                    **({"url": f"{base}products/#{c['id']}"} if base else {}),
                }
                for c in DATA["categories"]
            ],
        },
    }
    if base:
        store["url"] = base
    return store


def schema_faq(faqs):
    ids = schema_ids()
    node = {
        "@type": "FAQPage",
        "@id": ids["faqpage"],
        "isPartOf": {"@id": ids["website"]},
        "about": {"@id": ids["store"]},
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["question"],
                "acceptedAnswer": {"@type": "Answer", "text": item["answer"]},
            }
            for item in faqs
        ],
    }
    if ids["base"]:
        node["url"] = f"{ids['base']}#faq"
    return node


def render_faq_section(faqs):
    cards = "".join(
        f'''<article class="faq-item" id="faq-{e(item["id"])}">
  <h3>{e(item["question"])}</h3>
  <p>{e(item["answer"])}</p>
</article>'''
        for item in faqs
    )
    return f'''<section class="section alt" id="faq">
  <div class="wrap">
    <div class="section-head">
      <div><p class="kicker">Frequently asked questions</p><h2>Common buyer questions</h2></div>
      <a class="btn btn-wa" href="{wa_link('Namaste, I have a question about a wholesale hardware order.')}" target="_blank" rel="noopener">{icon("wa")}Ask on WhatsApp</a>
    </div>
    <div class="faq-grid">{cards}</div>
  </div>
</section>'''


def contact_buttons(text, cls="", depth=0, secondary="directions"):
    if secondary == "visit":
        second = f'<a class="btn btn-ghost" href="{"../" * depth}#visit">{icon("store")}Visit the shop</a>'
    else:
        second = f'<a class="btn btn-ghost" href="{DIRECTIONS}" target="_blank" rel="noopener">{icon("nav")}Get directions</a>'
    return f'''<div class="cta-row {cls}">
  <a class="btn btn-wa" href="{wa_link(text)}" target="_blank" rel="noopener">{icon("wa")}Get wholesale quote</a>
  {second}
</div>'''


def hours_table():
    rows = "".join(f'<tr data-day="{i}"><th scope="row">{d}</th><td>{h}</td></tr>' for i, (d, h) in enumerate(SHOP["hours"]))
    return f'<table class="hours"><caption class="sr">Opening hours</caption>{rows}</table>'


# ---------------------------------------------------------------- pages
def page_home():
    faqs = resolve_faqs()
    featured = [p for p in PRODUCTS if p["featured"]]
    mosaic_ids = ["gi-wire", "hammers", "chipboard-screws", "spanners"]
    by_slug = {p["slug"]: p for p in PRODUCTS}
    mosaic = "".join(
        f'<a href="products/{s}/" class="m-{i}"><img src="{img_base(by_slug[s], 1, 0, True)}" alt="{e(by_slug[s]["name"])}" width="640" height="480"{"" if i < 2 else " loading=\"lazy\""}><span>{e(by_slug[s]["name"])}</span></a>'
        for i, s in enumerate(mosaic_ids))
    cats = "".join(f'''<a class="cat" href="products/#{c["id"]}">
  <span class="cat-count">{sum(p["category"] == c["id"] for p in PRODUCTS)}</span>
  <strong>{e(c["name"])}</strong><span class="hi" lang="hi">{e(c["hi"])}</span>
  <p>{e(c["blurb"])}</p>{icon("arrow")}</a>''' for c in DATA["categories"])
    also = "".join(f"<li>{e(x)}</li>" for x in DATA["alsoAvailable"])
    years = date.today().year - SHOP["since"]
    wa_quote = wa_link("Namaste, I want a wholesale quote. My requirement:\n1. \n2. \n3. ")
    people = "".join(f'<div class="contact-card">{icon("users")}<span><strong>{e(n)}</strong></span></div>' for n in SHOP["people"])
    body = f'''
<section class="hero">
  <div class="wrap hero-in">
    <div class="hero-copy">
      <p class="eyebrow">{icon("store")}Since {SHOP['since']} · Rampura, Kota</p>
      <h1>Wholesale iron &amp; hardware, <em>supplied in bulk.</em></h1>
      <p class="hero-hi" lang="hi">{e(SHOP['name_hi'])} — {e(SHOP['tagline_hi'])}</p>
      <p class="lead">Wholesale supplier of binding wire, nails, screws in every size, hand tools, machines and welding supplies to hardware retailers, contractors, builders and fabricators across Kota.</p>
      {contact_buttons("Namaste, I want a wholesale quote for some hardware items.")}
      <p class="hero-hours">{icon("clock")}<span>{e(SHOP['hours_text'])}</span><span class="open-badge" data-open-status hidden></span></p>
    </div>
    <div class="mosaic">{mosaic}</div>
  </div>
</section>

<section class="stats" aria-label="Key facts">
  <div class="wrap stats-in">
    <div><strong>{SHOP['since']}</strong><span>Established, {years}+ years in trade</span></div>
    <div><strong>{SHOP["products_in_stock"]}+</strong><span>Products in stock</span></div>
    <div><strong>All sizes</strong><span>Screws, nails &amp; fasteners</span></div>
    <div><strong>Bulk</strong><span>Wholesale rates on large orders</span></div>
  </div>
</section>

<section class="section" id="regular">
  <div class="wrap">
    <div class="section-head">
      <div><p class="kicker">Moving in bulk every day</p><h2>Our regular stock</h2></div>
      <a class="btn btn-ghost" href="products/">All products {icon("arrow")}</a>
    </div>
    <div class="grid">{"".join(product_card(p, 0) for p in featured)}</div>
  </div>
</section>

<section class="section alt" id="wholesale">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Wholesale &amp; bulk orders</p><h2>Built for trade buyers</h2></div></div>
    <div class="buyers">
      <div class="buyer">{icon("store")}<strong>Hardware retailers</strong><p>Restock wire, nails, screws and tools for your counter at wholesale rates.</p></div>
      <div class="buyer">{icon("hard-hat")}<strong>Contractors &amp; builders</strong><p>Binding wire, nails, chisels, hammers and site consumables in site quantities.</p></div>
      <div class="buyer">{icon("flame")}<strong>Fabricators &amp; welders</strong><p>Welding rods, SDS screws, cutting wheels, flap discs and wire brushes by the box.</p></div>
      <div class="buyer">{icon("saw")}<strong>Carpenters &amp; interior teams</strong><p>Chipboard, black and nickel screws in every size, hinges, fittings and hand tools.</p></div>
    </div>
    <div class="howto">
      <h3>How to place a bulk order</h3>
      <ol class="steps">
        <li><span class="n">1</span><span><strong>Send your list</strong>WhatsApp the items, sizes and quantities you need.</span></li>
        <li><span class="n">2</span><span><strong>Get today's rate</strong>We reply with wholesale rates and stock. Iron rates move daily.</span></li>
        <li><span class="n">3</span><span><strong>Collect or request dispatch</strong>Pick up from our {e(SHOP['street'])} shop or request local tempo/transport dispatch (freight extra).</span></li>
      </ol>
      <a class="btn btn-wa" href="{wa_quote}" target="_blank" rel="noopener">{icon("list")}Send your requirement list</a>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Browse</p><h2>Shop by category</h2></div></div>
    <div class="cats">{cats}</div>
  </div>
</section>

<section class="section alt" id="about">
  <div class="wrap about">
    <div>
      <p class="kicker">About us · Est. {SHOP['since']}</p>
      <h2>A family wholesale business, trading since {SHOP['since']}</h2>
      <p>{e(SHOP['name'])} has been an iron and hardware merchant in Rampura, one of Kota's old trading markets, since {SHOP['since']}. For more than {years} years we have supplied the material that keeps construction, fabrication and carpentry moving: binding wire, nails, screws, tools and machine consumables.</p>
      <p>Today we supply wholesale and bulk orders to retailers, contractors and workshops. This website lists only our main lines. If you don't see an item, send us a WhatsApp and we'll tell you whether it's in stock.</p>
    </div>
    <ul class="points">
      <li>{icon("box")}<span><strong>Deep stock, all sizes</strong>Screws, nails and fasteners in every size, ready for large orders.</span></li>
      <li>{icon("tag")}<span><strong>Wholesale rates</strong>Competitive bulk pricing, quoted daily against the iron market.</span></li>
      <li>{icon("check")}<span><strong>Trusted brands</strong>Sudhir, SARR, Matrix, Yorker, Sania and other names the trade asks for.</span></li>
      <li>{icon("store")}<span><strong>{years}+ years in Rampura</strong>Established {SHOP['since']}, serving Kota's builders and dealers.</span></li>
    </ul>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">And much more</p><h2>Also available at the shop</h2></div></div>
    <ul class="chips">{also}</ul>
  </div>
</section>

<section class="section alt" id="card">
  <div class="wrap vcard">
    <figure class="vcard-figure">
      <img src="assets/img/visiting-card.webp" alt="Visiting card of {e(SHOP['name'])}, Iron &amp; Hardware Merchant, Rampura, Kota" width="1050" height="600" loading="lazy">
    </figure>
    <div>
      <p class="kicker">Visiting card</p>
      <h2>Our visiting card</h2>
      
      <p class="lead">Save it to your phone or share it with your team so the right people know where to buy in bulk.</p>
      <a class="btn btn-ghost" href="assets/img/visiting-card.webp" download="madanlal-mohanlal-and-sons-visiting-card.webp">{icon("download")}Download visiting card</a>
    </div>
  </div>
</section>

<section class="section" id="visit">
  <div class="wrap visit">
    <div class="visit-info">
      <p class="kicker">Visit us</p>
      <h2>Find the shop</h2>
      
      <address><strong>{e(SHOP['name'])}</strong><br>{e(SHOP['address'])}<br><span lang="hi">{e(SHOP['address_hi'])}</span></address>
      <div class="hours-box">
        <p class="hours-head">{icon("clock")}<strong>Opening hours</strong><span class="open-badge" data-open-status hidden></span></p>
        {hours_table()}
      </div>
      <div class="contacts">
        {people}
        <a class="contact-card wa-card" href="{wa_link('Namaste, I want a wholesale quote for some hardware items.')}" target="_blank" rel="noopener">{icon("wa")}<span><strong>Chat on WhatsApp</strong>Send your requirement list</span></a>
      </div>
      <div class="cta-row">
        <a class="btn btn-accent" href="{DIRECTIONS}" target="_blank" rel="noopener">{icon("nav")}Get directions</a>
        <a class="btn btn-ghost" href="{SHOP['maps_place']}" target="_blank" rel="noopener">{icon("pin")}Open in Google Maps</a>
      </div>
    </div>
    <div class="map"><iframe title="Map showing {e(SHOP['name'])} in Rampura, Kota" src="{MAP_EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
  </div>
</section>
{render_faq_section(faqs)}'''
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [schema_website(), schema_store(), schema_faq(faqs)],
    }
    return layout(title=f"{SHOP['name']} | Wholesale Iron & Hardware, Kota",
                  desc=f"Wholesale iron & hardware merchant since {SHOP['since']} in Rampura, {SHOP['city']}: binding wire, nails, screws, hand tools, power tools, welding rods & fasteners.",
                  body=body, depth=0, active="home", path="", jsonld=jsonld, og_image="assets/img/visiting-card.webp")


def page_catalogue():
    filters = '<button type="button" class="filter is-on" data-filter="all" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" class="filter" data-filter="{c["id"]}" aria-pressed="false">{e(c["name"])}</button>' for c in DATA["categories"])
    body = f'''
<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a><span>/</span><span aria-current="page">Products</span></nav>
    <h1>Products</h1>
    
    <p class="lead">Our main wholesale lines. Screws, nails and fasteners are stocked in all sizes. Rates change daily, so WhatsApp your quantities for today's bulk price. If you need something not listed here, just ask.</p>
    <div class="toolbar">
      <label class="search">{icon("search")}<span class="sr">Search products</span><input type="search" id="q" placeholder="Search in English or Hindi: wire, कील, पाना…" autocomplete="off"></label>
      <div class="filters" role="group" aria-label="Filter by category">{filters}</div>
    </div>
  </div>
</section>
<section class="section tight">
  <div class="wrap">
    <h2 class="sr">All wholesale products</h2>
    <div class="grid" id="catalogue">{"".join(product_card(p, 1) for p in PRODUCTS)}</div>
    <p class="empty" id="empty" hidden>No match on the website. We probably still have it. <a href="{wa_link('Namaste, do you have this item?')}" target="_blank" rel="noopener">Ask us on WhatsApp</a>.</p>
  </div>
</section>'''
    ids = schema_ids()
    base = ids["base"]
    title = f"Wholesale Hardware Products | {SHOP['name']}, Kota"
    desc = f"Wholesale wire, nails, screws in all sizes, hand tools, power tools, welding supplies & hardware from {SHOP['name']}, Rampura, {SHOP['city']}."
    list_id = f"{base}products/#list"
    collection_page = {
        "@type": "CollectionPage",
        "@id": f"{base}products/#webpage",
        "name": title,
        "description": desc,
        "isPartOf": {"@id": ids["website"]},
        "about": {"@id": ids["store"]},
        "mainEntity": {"@id": list_id},
        **({"url": f"{base}products/"} if base else {}),
    }
    item_list = {
        "@type": "ItemList",
        "@id": list_id,
        "numberOfItems": len(PRODUCTS),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": p["name"],
                **({"url": f"{base}products/{p['slug']}/"} if base else {}),
            }
            for i, p in enumerate(PRODUCTS)
        ],
    }
    crumbs = [("Home", ""), ("Products", "products/")]
    jsonld = {"@context": "https://schema.org", "@graph": [collection_page, item_list, schema_breadcrumbs(crumbs)]}
    return layout(title=title, desc=desc, body=body, depth=1, active="products", path="products/",
                  jsonld=jsonld, og_image="assets/img/visiting-card.webp")


def page_product(p):
    depth = 2
    cat = CATS[p["category"]]
    images = p.get("images", [])
    videos = p.get("videos", [])
    if images or videos:
        n = len(images)
        stage = []
        if images:
            stage.append(f'<img id="main-img" src="{img_base(p, 1, depth)}" alt="{e(p["name"])}, photo 1 of {n}" decoding="async">')
        if videos:
            v0 = videos[0]
            v0_label = v0.get("label") or f"{p['name']} video"
            preload = "none" if images else "metadata"
            hidden = " hidden" if images else ""
            stage.append(
                f'<video id="main-video" src="{video_base(v0["file"], depth)}" poster="{video_base(v0["poster"], depth)}" '
                f'controls muted playsinline preload="{preload}" aria-label="{e(v0_label)}"{hidden}></video>'
            )
        thumb_btns = [
            f'<button type="button" class="thumb{" is-on" if i == 1 else ""}" data-full="{img_base(p, i, depth)}" data-alt="{e(p["name"])}, photo {i} of {n}" aria-label="Show photo {i}" aria-pressed="{"true" if i == 1 else "false"}"><img src="{img_base(p, i, depth, True)}" alt="" loading="lazy" width="640" height="480"></button>'
            for i in range(1, n + 1)
        ]
        for j, v in enumerate(videos, start=1):
            label = v.get("label") or f"{p['name']} video {j}"
            active_v = n == 0 and j == 1
            vid_src = video_base(v["file"], depth)
            poster_src = video_base(v["poster"], depth)
            thumb_btns.append(
                f'<button type="button" class="thumb thumb-video{" is-on" if active_v else ""}" data-video="{vid_src}" data-poster="{poster_src}" '
                f'data-label="{e(label)}" title="{e(label)}" aria-label="Play video: {e(label)}" aria-pressed="{"true" if active_v else "false"}">'
                f'<img src="{poster_src}" alt="" loading="lazy" width="640" height="480"><span class="thumb-play" aria-hidden="true">{icon("play")}</span></button>'
            )
        thumbs = "" if len(thumb_btns) <= 1 else '<div class="thumbs">' + "".join(thumb_btns) + "</div>"
        gallery = f'<div class="gallery"><div class="frame">{"".join(stage)}</div>{thumbs}</div>'
    else:
        gallery = f'<div class="gallery"><div class="frame">{illustration(p.get("icon", "screw"), p["name"])}</div></div>'
    variants = "".join(f"<li>{e(v)}</li>" for v in p["variants"])
    uses = "".join(f"<li>{icon('check')}{e(u)}</li>" for u in p["uses"])
    related = [q for q in PRODUCTS if q["category"] == p["category"] and q["slug"] != p["slug"]]
    if len(related) < 3:
        related += [q for q in PRODUCTS if q["featured"] and q["slug"] != p["slug"] and q not in related][: 3 - len(related)]
    related_html = "".join(product_card(q, depth) for q in related[:4])
    idx = PRODUCTS.index(p)
    prev_p, next_p = PRODUCTS[idx - 1], PRODUCTS[(idx + 1) % len(PRODUCTS)]
    enquiry = f"Namaste, I want a wholesale quote for {p['name']} ({p['hi']}).\nSize / type: \nQuantity: "
    body = f'''
<section class="page-head slim">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="../../">Home</a><span>/</span><a href="../">Products</a><span>/</span><a href="../#{cat["id"]}">{e(cat["name"])}</a><span>/</span><span aria-current="page">{e(p["name"])}</span></nav>
  </div>
</section>
<section class="section tight">
  <div class="wrap product">
    {gallery}
    <div class="p-info">
      <a class="tag" href="../#{cat["id"]}">{e(cat["name"])}</a>
      <h1>{e(p["name"])}</h1>
      <p class="p-hi" lang="hi">{e(p["hi"])}</p>
      <p class="lead">{e(p["summary"])}</p>
      <h2 class="mini">Sizes &amp; types</h2>
      <ul class="variants">{variants}</ul>
      {contact_buttons(enquiry, "p-cta", depth, "visit")}
      <p class="note">{icon("tag")}<span>Wholesale rates on bulk orders. Rates move daily with the market, so send your quantity on WhatsApp for today's price.</span></p>
    </div>
  </div>
</section>
<section class="section tight">
  <div class="wrap detail-grid">
    <div class="panel"><h2>About this product</h2><p>{e(p["description"])}</p></div>
    <div class="panel"><h2>Commonly used for</h2><ul class="uses">{uses}</ul></div>
  </div>
</section>
<section class="section alt">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">You may also need</p><h2>Related products</h2></div><a class="btn btn-ghost" href="../">All products {icon("arrow")}</a></div>
    <div class="grid">{related_html}</div>
    <nav class="pager" aria-label="More products">
      <a href="../{prev_p["slug"]}/">{icon("back")}<span><small>Previous</small>{e(prev_p["name"])}</span></a>
      <a href="../{next_p["slug"]}/" class="next"><span><small>Next</small>{e(next_p["name"])}</span>{icon("arrow")}</a>
    </nav>
  </div>
</section>'''
    ids = schema_ids()
    base = ids["base"]
    title = f"{p['name']} ({p['hi']}) — Wholesale in {SHOP['city']}"
    desc = f"{p['summary']} Wholesale in {SHOP['city']} · {SHOP['name']}."
    crumbs = [("Home", ""), ("Products", "products/"), (cat["name"], f"products/#{cat['id']}"), (p["name"], f"products/{p['slug']}/")]
    og_image = f"assets/img/products/{p['slug']}-1.webp" if p["images"] else "assets/img/visiting-card.webp"
    item_page = {
        "@type": "ItemPage",
        "@id": f"{base}products/{p['slug']}/#webpage",
        "name": title,
        "description": desc,
        "isPartOf": {"@id": ids["website"]},
        "about": {"@id": ids["store"]},
        **({"url": f"{base}products/{p['slug']}/"} if base else {}),
    }
    if p["images"] and base:
        item_page["primaryImageOfPage"] = {
            "@type": "ImageObject",
            "url": f"{base}{og_image}",
        }
    jsonld = {"@context": "https://schema.org", "@graph": [item_page, schema_breadcrumbs(crumbs)]}
    return layout(title=title, desc=desc, body=body, depth=depth, active="products", path=f"products/{p['slug']}/",
                  jsonld=jsonld, og_image=og_image)


def page_404():
    body = f'''<section class="section"><div class="wrap center">
<p class="kicker">404</p><h1>Page not found</h1>
<p class="lead">That page doesn't exist, but the shop does.</p>
<div class="cta-row center"><a class="btn btn-accent" href="/">Go to home</a><a class="btn btn-ghost" href="/products/">See products</a></div>
</div></section>'''
    # 404 is served from any path, so it uses root-absolute asset links.
    html = layout(title=f"Page not found | {SHOP['name']}", desc="Page not found.", body=body, depth=0, active="",
                  path="404.html", canonical=False, noindex=True)
    return (html.replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/')
                .replace('href="products/', 'href="/products/').replace('href="./"', 'href="/"').replace('href="#', 'href="/#'))


def write(rel, html):
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def main():
    prod_dir = ROOT / "products"
    if prod_dir.exists():
        shutil.rmtree(prod_dir)  # drop pages for products removed from the JSON
    write("index.html", page_home())
    write("products/index.html", page_catalogue())
    for p in PRODUCTS:
        write(f"products/{p['slug']}/index.html", page_product(p))
    write("404.html", page_404())
    if SITE_URL:
        urls = ["", "products/"] + [f"products/{p['slug']}/" for p in PRODUCTS]
        write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
              + "".join(f"  <url><loc>{SITE_URL}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
        write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"Built home, catalogue, {len(PRODUCTS)} product pages, 404.")


if __name__ == "__main__":
    main()
