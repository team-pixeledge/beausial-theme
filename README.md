# Beausial

Beausial's Shopify theme (beausial.com — Horizon 4.5.0, PKR, Pakistan), plus the tools to
copy the live store's data into a demo store so the two can be compared side by side.

The repo root is the theme (Shopify's GitHub connection reads it from there). Stock Horizon
4.5.0 is the first commit; everything after it is Beausial's look and our changes.

- `sections/marquee-announcement-bar`, `shop-by-category`, `slideshow-carousel`,
  `trending-showcase`, `why-choose-us` — Beausial's custom sections, rebuilt from the live
  site (`tools/port_sections.py`, sources in `tools/live-src/`).
- `templates/index.json`, `sections/header-group.json`, `sections/footer-group.json` — the
  live home page, header and footer layout (`tools/build_templates.py`).
- `config/settings_data.json` — brand settings: Jost / Outfit / Poppins / Urbanist, red
  #E91B0B buttons and sale badges, 8px corners, black #111111 header and footer.

- `scripts/demo-store/` — copies the live store's real data into a demo store, so the
  new work can be compared side by side with beausial.com:
  - `scrape.mjs` reads beausial.com's public storefront (products, collections,
    policies, menus, home page images) into `content.json`. No login needed.
  - `import.mjs` writes `content.json` into the demo store via the Admin API.
    Credentials go in `scripts/demo-store/.env` (git-ignored, see `.env.example`).

```bash
node scripts/demo-store/scrape.mjs              # refresh content.json from the live site
node scripts/demo-store/import.mjs              # everything
node scripts/demo-store/import.mjs products     # one step: files | products | collections | policies | menus
```

Not copied (not public, or app-owned): Judge.me reviews, customers, orders,
inventory counts, theme settings / home page layout, metafields, discount codes.
