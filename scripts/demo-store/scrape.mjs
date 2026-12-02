#!/usr/bin/env node
/**
 * Reads beausial.com's PUBLIC storefront data (no login, no admin access) and
 * writes it to scripts/demo-store/content.json, ready for import.mjs:
 * products (variants, prices, images + alt), collections with their product
 * lists, store policies, the header / footer menus, and the home page's images
 * (banners, category circles) as Files.
 *
 *   node scripts/demo-store/scrape.mjs [https://beausial.com]
 */
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const SOURCE = (process.argv[2] || 'https://beausial.com').replace(/\/$/, '');
const UA = { 'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131 Safari/537.36' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function get(path, as = 'json') {
  for (let attempt = 0; attempt < 5; attempt++) {
    const res = await fetch(path.startsWith('http') ? path : SOURCE + path, { headers: UA });
    if (res.status === 429 || res.status >= 500) { await sleep(1500 * (attempt + 1)); continue; }
    if (!res.ok) throw new Error(`${res.status} ${path}`);
    return as === 'json' ? res.json() : res.text();
  }
  throw new Error(`Gave up on ${path}`);
}
const text = (html) => html.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
const abs = (u) => (u.startsWith('//') ? `https:${u}` : u.startsWith('/') ? SOURCE + u : u);
const noQuery = (u) => abs(u).replace(/\?.*$/, '');

// --- products --------------------------------------------------------------------
const products = [];
for (let page = 1; ; page++) {
  const { products: batch } = await get(`/products.json?limit=250&page=${page}`);
  if (!batch.length) break;
  products.push(...batch);
}
console.log(`Products: ${products.length}`);

// --- collections (with their product handles, in the store's order) ---------------
const { collections: rawCollections } = await get('/collections.json?limit=250');
const collections = [];
for (const c of rawCollections) {
  const handles = [];
  for (let page = 1; ; page++) {
    const { products: batch } = await get(`/collections/${c.handle}/products.json?limit=250&page=${page}`);
    if (!batch.length) break;
    handles.push(...batch.map((p) => p.handle));
    if (batch.length < 250) break;
  }
  collections.push({
    handle: c.handle,
    title: c.title,
    description: c.body_html || '',
    image: c.image?.src ? noQuery(c.image.src) : null,
    products: handles,
  });
}
console.log(`Collections: ${collections.length}`);

// --- policies ----------------------------------------------------------------------
const POLICY_TYPES = {
  'refund-policy': 'REFUND_POLICY',
  'privacy-policy': 'PRIVACY_POLICY',
  'shipping-policy': 'SHIPPING_POLICY',
  'terms-of-service': 'TERMS_OF_SERVICE',
  'contact-information': 'CONTACT_INFORMATION',
};
const policies = {};
for (const [handle, type] of Object.entries(POLICY_TYPES)) {
  try {
    const { policy } = await get(`/policies/${handle}.json`);
    if (policy?.body) policies[type] = policy.body;
  } catch (e) {
    console.warn(`  ! policy ${handle}: ${e.message}`);
  }
}
console.log(`Policies: ${Object.keys(policies).length}`);

// --- menus + home page images ---------------------------------------------------------
const home = await get('/', 'text');
function linksIn(html) {
  const out = [];
  for (const [, url, label] of html.matchAll(/<a[^>]*href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g)) {
    const title = text(label);
    if (!title || !/^\/(collections|products|pages|policies|blogs|search)/.test(url) && url !== '/') continue;
    if (url === '/') continue;
    if (!out.some((l) => l.url === url && l.title === title)) out.push({ title, url });
  }
  return out;
}
const header = home.slice(home.indexOf('<header-component'), home.indexOf('</header-component>'));
const footer = home.slice(home.lastIndexOf('<footer'));
const menus = {
  // The header repeats some links (e.g. "Korean Beauty" after "K-Beauty"); keep the
  // first link per URL, except "Shop All", which shares its URL with the sale link.
  'main-menu': {
    title: 'Main menu',
    items: linksIn(header).filter((l, i, all) => l.title === 'Shop All' || all.findIndex((x) => x.url === l.url) === i),
  },
  footer: {
    title: 'Footer menu',
    // footer: menu links + policies, not product cards from the cart drawer
    items: linksIn(footer).filter((l) => !l.url.startsWith('/products/') && l.title !== 'Continue shopping'),
  },
};
console.log(`Menus: main ${menus['main-menu'].items.length}, footer ${menus.footer.items.length}`);

const files = [];
for (const [, src] of home.matchAll(/(?:src|srcset)="((?:https:)?\/\/[^"\s]*?\/cdn\/shop\/files\/[^"\s?]+)/g)) {
  const url = noQuery(src);
  const filename = decodeURIComponent(url.split('/').pop());
  if (!files.some((f) => f.filename === filename)) files.push({ filename, src: url });
}
console.log(`Home page files: ${files.length}`);

// --- write -----------------------------------------------------------------------------
const content = {
  source: SOURCE,
  scrapedAt: new Date().toISOString(),
  shop: {
    name: 'Beausial',
    currency: 'PKR',
    phone: '+923438153682',
    email: 'contact.beausial@gmail.com',
    social: {
      facebook: 'https://www.facebook.com/officialbeausial/',
      instagram: 'https://www.instagram.com/officialbeausial/',
    },
  },
  products: products.map((p) => ({
    handle: p.handle,
    title: p.title,
    body_html: p.body_html || '',
    vendor: p.vendor,
    product_type: p.product_type,
    tags: p.tags,
    published_at: p.published_at,
    options: p.options.map((o) => ({ name: o.name, values: o.values })),
    variants: p.variants.map((v) => ({
      title: v.title,
      options: [v.option1, v.option2, v.option3].filter((x) => x != null),
      price: v.price,
      compare_at_price: v.compare_at_price,
      sku: v.sku,
      grams: v.grams,
      available: v.available,
      requires_shipping: v.requires_shipping,
      taxable: v.taxable,
    })),
    images: p.images.map((i) => ({ src: noQuery(i.src), alt: i.alt || p.title })),
  })),
  collections,
  pages: [],
  blog: null,
  policies,
  menus,
  files,
};
writeFileSync(join(here, 'content.json'), JSON.stringify(content, null, 2));
console.log(`\nWrote ${join(here, 'content.json')}`);
