# Amaru Collections — pre-sale site

Static site (HTML / CSS / vanilla JS, no build step) + Supabase for the waitlist.
Stripe Checkout will be added with the shop pages via a small Supabase Edge Function.

```
site/
  index.html              Home: opening film, map of the four cultures, waitlist
  shop.html               Pre-order: all products
  shop/<id>.html          Product pages (generated, see below)
  cultures.html           Tairona, Zenú, Quimbaya, Calima: history, our pieces, our artisans
  our-story.html          Our Story (menu: Our Ethos, Founders under it)
  founders.html           The two founders
  our-ethos.html          Our Ethos
  shipping-returns.html   Delivery, returns, care
  privacy.html, bag.html
  css/styles.css          All styles (palette and fonts at the top)
  js/config.js            Supabase keys, social links, email, opening film clips  ← fill in
  js/layout.js            Shared header (logo + menu) and footer
  js/map.js               Places the culture drawings and names on the map
  assets/map/             Grey stone map + ochre drawings (made by scripts/build_map.py)
  js/main.js              Menus, bag, product cards, film, gallery, waitlist form
  js/products.js          Product list (generated, see below)
scripts/build_products.py Product names, cultures, prices, descriptions, images  ← edit here
scripts/build_map.py      Rebuilds the map images (needs: pip install pillow numpy)
scripts/build_product_images.py  Re-lights and re-sizes the earring photos (set real lengths in DROP_MM)
supabase/schema.sql       Waitlist table + security rules
```

## Products

Every product lives in `scripts/build_products.py`. Edit it, then run:

```bash
python3 scripts/build_products.py
```

This rewrites `site/js/products.js` and every page in `site/shop/`.

## Preview locally

```bash
python3 -m http.server 8080 --directory site
```

Then open http://localhost:8080

## Connect the waitlist to Supabase

1. Create a Supabase project.
2. SQL Editor → paste `supabase/schema.sql` → Run.
3. Settings → API → copy the Project URL and the `anon` public key into `site/js/config.js`.

Until step 3 is done, sign-ups are kept in the browser's localStorage only (for testing).
Sign-ups appear under Table Editor → `waitlist`.

## Placeholders

Search the project for `PLACEHOLDER` and `your-domain.example` to find everything that still needs real details.

## Languages

English only for now. Strings for the header and footer live in `js/layout.js`, keyed by locale. French and Spanish pages will go in `site/fr/` and `site/es/`
with `hreflang` links.

## Online preview (GitHub Pages)

The preview is served from the `gh-pages` branch, which holds only the `site` folder:
https://heloisecagol.github.io/Amaru-Collections/

After pushing changes to `main`, update the preview with:

```bash
git push -f origin "$(git subtree split --prefix=site main)":refs/heads/gh-pages
```

Every page has `<meta name="robots" content="noindex, nofollow">` so search engines skip the preview.
Remove that line (and the one in `scripts/build_products.py`) at launch.
