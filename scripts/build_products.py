#!/usr/bin/env python3
"""
Builds the product pages and the product list from one place.

    python3 scripts/build_products.py

Writes:
  site/js/products.js          — list used by the home page, shop and "You may also like"
  site/shop/<id>.html          — one product page per piece, all from the same template

To change a name, culture, price, description or image: edit PRODUCTS below and re-run.
Text marked [PLACEHOLDER] still needs the real details.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DOMAIN = "https://your-domain.example"  # [PLACEHOLDER] live domain

PH = '<span class="ph">[PLACEHOLDER{}]</span>'


def ph(note=""):
    return PH.format(": " + note if note else "")


# ---------------------------------------------------------------------------
# The collection. Images: first = main photo on black, then others in order.
# Culture names for 01–06 come from the original photo file names — confirm.
# ---------------------------------------------------------------------------
PRODUCTS = [
    {
        "id": "calima-nariguera",
        "name": "Nariguera Earrings",
        "culture": "Calima",
        "price": 69,
        "images": [
            ("assets/products/calima-nariguera/hero.webp", 1024, 1536,
             "A pair of Nariguera Earrings on black: spiral studs with rounded gold drops set with coiled spirals"),
            ("assets/products/calima-nariguera/worn.webp", 1024, 1536,
             "Nariguera Earrings worn: a spiral stud with a rounded gold drop set with coiled spirals"),
        ],
        "desc": "A faithful replica of a Calima nariguera, a nose ornament held in the Museo del Oro, Bogotá, "
                "reworked as a pair of drop earrings: a spiral stud, a short chain, and a rounded gold drop set "
                "with coiled spirals.",
    },
    {
        "id": "earring-01",
        "name": "Chest Plate Earrings",
        "culture": "Tairona",
        "price": 69,
        "images": [
            ("assets/products/earring-01/hero.jpg", 1080, 1350,
             "A gold earring: a carved bar at the top and a square plaque with a geometric fret pattern hanging from two rings"),
        ],
        "desc": "A carved bar and a square plaque worked with a stepped fret pattern, hanging from two rings. "
                "A faithful replica of " + ph("the original piece") + " in the Museo del Oro, Bogotá.",
            },
    {
        "id": "earring-02",
        "name": "Open Drop Earrings",
        "culture": "Zenú",
        "price": 69,
        "images": [
            ("assets/products/earring-02/hero.jpg", 1080, 1350,
             "A gold drop earring: a round stud with a twisted rope border and an open triangular pendant with ribbed ends"),
        ],
        "desc": "A round stud with a twisted rope border and an open, triangular pendant with ribbed ends. "
                "A faithful replica of " + ph("the original piece") + " in the Museo del Oro, Bogotá.",
            },
    {
        "id": "earring-03",
        "name": "Tapered Bar Earrings",
        "culture": "Quimbaya",
        "price": 69,
        "images": [
            ("assets/products/earring-03/hero.jpg", 1080, 1350,
             "A tapered gold bar earring with a spiral motif at the top and two beaded bands at the base"),
        ],
        "desc": "A tapered gold bar with a spiral motif at the top and two beaded bands at the base. "
                "A faithful replica of " + ph("the original piece") + " in the Museo del Oro, Bogotá.",
            },
    {
        "id": "earring-04",
        "name": "Spiral Filigree Earrings",
        "culture": "Zenú",
        "price": 89,
        "images": [
            ("assets/products/earring-04/hero.jpg", 1080, 1350,
             "A round gold earring: a spiral stud and an open disc of coiled spirals around a ribbed ring"),
        ],
        "desc": "A spiral stud and an open disc of coiled filigree spirals around a ribbed ring. "
                "A faithful replica of " + ph("the original piece") + " in the Museo del Oro, Bogotá.",
            },
    {
        "id": "earring-05",
        "name": "Crescent Earrings",
        "culture": "Zenú",
        "price": 89,
        "images": [
            ("assets/products/earring-05/hero.jpg", 1080, 1350,
             "A gold earring: a stud with a beaded border and a smooth crescent with a beaded rim"),
        ],
        "desc": "A stud with a beaded border and a smooth, full crescent edged with granulation. "
                "A faithful replica of " + ph("the original piece") + " in the Museo del Oro, Bogotá.",
            },
    {
        "id": "earring-06",
        "name": "Half-Moon Earrings",
        "culture": "Zenú",
        "price": 89,
        "images": [
            ("assets/products/earring-06/hero.jpg", 1080, 1350,
             "A gold half-moon earring: a spiral stud and a fan of concentric lines with a beaded band"),
        ],
        "desc": "A spiral stud and a half-moon fan of concentric filigree lines crossed by a beaded band. "
                "A faithful replica of " + ph("the original piece") + " in the Museo del Oro, Bogotá.",
            },
]


# ---------------------------------------------------------------------------
# products.js
# ---------------------------------------------------------------------------
def write_products_js():
    items = []
    for p in PRODUCTS:
        items.append({
            "id": p["id"],
            "name": {"en": p["name"]},
            "culture": {"en": p["culture"] + " culture"} if p.get("culture") else None,
            "price": p["price"],
            "url": f"shop/{p['id']}.html",
            "images": [{"src": s, "w": w, "h": h} for s, w, h, _ in p["images"]],
            # shown on hover in product cards: only a real photo of the earring being worn
            "hover": next(({"src": s, "w": w, "h": h} for s, w, h, _ in p["images"] if "worn" in s), None),
        })
    body = json.dumps(items, ensure_ascii=False, indent=2)
    (SITE / "js" / "products.js").write_text(
        "/*\n * Generated by scripts/build_products.py — edit PRODUCTS there and re-run.\n"
        " * Prices in EUR, VAT included.\n */\n"
        f"window.AMARU_PRODUCTS = {body};\n"
    )


# ---------------------------------------------------------------------------
# Product page
# ---------------------------------------------------------------------------
FONTS = ("https://fonts.googleapis.com/css2?family=Cardo:ital@0;1&family=Figtree:wght@400;500&family=Newsreader:ital,"
         "opsz,wght@0,6..72,300;0,6..72,400;1,6..72,300;1,6..72,400&display=swap")


# [PLACEHOLDER] temporary artisan photos (Pexels, free licence) by culture, until we have our own
ARTISAN_PHOTOS = {"Tairona": "37345906", "Zenú": "31094159", "Quimbaya": "7167017", "Calima": "38239304"}


def artisan_photo(culture):
    pid = ARTISAN_PHOTOS.get(culture, "37345906")
    return f"https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=800"


def page(p):
    e = html.escape
    name, culture, pid = p["name"], p.get("culture"), p["id"]
    title = f"{name}, {culture} culture" if culture else name
    first = p["images"][0]
    og_image = f"{DOMAIN}/{first[0]}"

    def load(i):
        return ' fetchpriority="high"' if i == 0 else ' loading="lazy"'

    slides = "\n".join(
        f'          <figure class="viewer__slide" id="{pid}-img-{i + 1}">'
        f'<img src="../{s}" alt="{e(a)}" width="{w}" height="{h}"{load(i)}></figure>'
        for i, (s, w, h, a) in enumerate(p["images"])
    )
    thumbs = "\n".join(
        f'          <li><button type="button" aria-current="{"true" if i == 0 else "false"}" aria-label="Show image {i + 1}">'
        f'<img src="../{s}" alt="" width="{w}" height="{h}" loading="lazy"></button></li>'
        for i, (s, w, h, _) in enumerate(p["images"])
    )
    culture_line = f'<p class="product__culture">{e(culture)} culture</p>' if culture else ""

    if len(p["images"]) > 1:
        gallery = f"""      <div class="gallery" data-gallery>
        <div class="viewer-wrap">
          <div class="viewer" tabindex="0" aria-label="Product images, scroll down for more">
{slides}
          </div>
          <span class="viewer__hint" aria-hidden="true">Swipe down</span>
        </div>
        <ul class="thumbs" aria-label="Choose an image">
{thumbs}
        </ul>
      </div>"""
    else:  # one photo: no thumbnails, no swipe hint
        gallery = f"""      <div class="gallery gallery--single">
        <div class="viewer-wrap">
          <div class="viewer" aria-label="Product image">
{slides}
          </div>
        </div>
      </div>"""

    return f"""<!doctype html>
<html lang="en" class="no-js" data-base="../">
<head>
  <meta charset="utf-8">
  <!-- Preview only: keep out of search engines until launch. Remove this line at launch. -->
  <meta name="robots" content="noindex, nofollow">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <!-- Generated by scripts/build_products.py — edit the script, not this file. -->
  <title>{e(title)} | Amaru Collections</title>
  <meta name="description" content="{e(title)}: handmade gold earrings recreated from ancestral Colombian goldwork by Colombian artisans. Pre-order, limited quantities.">
  <meta name="theme-color" content="#FAF7F2">
  <link rel="canonical" href="{DOMAIN}/shop/{pid}.html">

  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Amaru Collections">
  <meta property="og:title" content="{e(title)} — Amaru Collections">
  <meta property="og:description" content="Recreated from ancestral Colombian goldwork and handmade by Colombian artisans.">
  <meta property="og:url" content="{DOMAIN}/shop/{pid}.html">
  <meta property="og:image" content="{og_image}">
  <meta property="og:image:alt" content="{e(first[3])}">
  <meta property="product:price:amount" content="{p['price']}">
  <meta property="product:price:currency" content="EUR">
  <meta name="twitter:card" content="summary_large_image">

  <link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="../assets/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{FONTS}" rel="stylesheet">
  <link rel="stylesheet" href="../css/styles.css">

  <script type="application/ld+json">
  {json.dumps({
      "@context": "https://schema.org", "@type": "Product", "name": title,
      "image": [f"{DOMAIN}/{s}" for s, *_ in p["images"]],
      "brand": {"@type": "Brand", "name": "Amaru Collections"},
      "offers": {"@type": "Offer", "url": f"{DOMAIN}/shop/{pid}.html", "price": str(p["price"]),
                 "priceCurrency": "EUR", "availability": "https://schema.org/PreOrder"},
  }, ensure_ascii=False)}
  </script>
</head>
<body data-page="shop">
  <header id="site-header"></header>

  <main id="main">
    <article class="product">
      <!-- Images: scroll or swipe down through them, or click a thumbnail -->
{gallery}

      <div class="product__info">
        <nav class="crumbs" aria-label="Breadcrumb">
          <a href="../shop.html">Pre-order</a> / <span aria-current="page">{e(name)}</span>
        </nav>

        <h1 class="product__name">{e(name)}</h1>
        {culture_line}
        <p class="product__price">€{p['price']}</p>

        <p class="product__desc">{p['desc']}</p>

        <button class="btn btn--block product__cta" type="button" data-add-to-bag="{pid}">Add to bag</button>
        <p class="product__status" data-bag-status role="status" hidden></p>
        <p class="product__note">Pre-order: your pair is made by hand for you and ships by {ph("estimated delivery date")}.</p>

        <div class="details">
          <details>
            <summary>Materials</summary>
            <div class="details__body">
              <p>Sterling silver, plated with 2.5 microns of 24-karat gold.</p>
              <p>We chose a sterling silver base rather than brass, so the gold keeps its colour and wears well over time.</p>
            </div>
          </details>

          <details>
            <summary>Details &amp; size</summary>
            <div class="details__body">
              <dl class="spec">
                <div><dt>Total drop</dt><dd>{ph("mm")}</dd></div>
                <div><dt>Width</dt><dd>{ph("mm")}</dd></div>
                <div><dt>Weight per earring</dt><dd>{ph("g")}</dd></div>
                <div><dt>Fastening</dt><dd>{ph("e.g. post and butterfly back")}</dd></div>
              </dl>
            </div>
          </details>
        </div>
      </div>
    </article>

    <section class="product-more" aria-labelledby="made-by-title">
      <figure class="product-more__photo">
        <!-- [PLACEHOLDER] temporary stock photo (Pexels) until we have our own artisan photos -->
        <img src="{artisan_photo(culture)}" alt="An artisan's hands at work on a piece of jewellery" loading="lazy">
      </figure>
      <div class="product-more__text">
        <p class="eyebrow">Made by</p>
        <h2 id="made-by-title">{ph("artisan name")}</h2>
        <div class="prose">
          <p>Handmade in {ph("workshop, town")}, Colombia, with centuries-old techniques: filigree, lost-wax casting and pre-Columbian alloying.</p>
          <p>10% of our gross profit goes back to the artisan communities. <a href="../our-ethos.html">Our ethos</a></p>
        </div>
      </div>
    </section>

    <section class="related" aria-labelledby="related-title">
      <h2 class="section-title" id="related-title">You may also like</h2>
      <div class="row" data-products="{pid}"></div>
    </section>
  </main>

  <footer id="site-footer"></footer>

  <script src="../js/config.js"></script>
  <script src="../js/products.js"></script>
  <script src="../js/layout.js"></script>
  <script src="../js/main.js"></script>
</body>
</html>
"""


def main():
    write_products_js()
    out = SITE / "shop"
    out.mkdir(exist_ok=True)
    for p in PRODUCTS:
        (out / f"{p['id']}.html").write_text(page(p))
        print("wrote", f"site/shop/{p['id']}.html")
    print("wrote site/js/products.js")


if __name__ == "__main__":
    main()
