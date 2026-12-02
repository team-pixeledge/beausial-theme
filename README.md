# Beausial

Work for beausial.com (Shopify, Horizon theme, PKR, Pakistan).

- `Beausial_Website_Improvement_Note.pdf` — the review shared with the client (2 Dec 2026).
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
