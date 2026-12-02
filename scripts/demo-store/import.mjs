#!/usr/bin/env node
/**
 * Copies beausial.com's public content (scripts/demo-store/content.json, made by
 * scrape.mjs) into a Shopify store so the new theme can be compared against the
 * live site with the same real data: home page images (Files, same filenames),
 * products with images and sale prices, collections, store policies, and the
 * main/footer menus. Everything is matched by handle / filename, so it is safe to re-run:
 * existing items are updated, never duplicated (product images are only added
 * to a product that has none yet).
 *
 * Credentials come from scripts/demo-store/.env (gitignored), never the repo:
 *   SHOPIFY_STORE=<demo-store>.myshopify.com
 *   SHOPIFY_ADMIN_TOKEN=shpat_...            (an installed app's Admin API token)
 * or, for a Dev Dashboard app installed on a store in the same organization:
 *   SHOPIFY_CLIENT_ID=...
 *   SHOPIFY_CLIENT_SECRET=...
 *
 * App scopes needed: write_products, write_files, write_content (policies),
 * write_online_store_navigation, write_publications (+ read_ of each),
 *
 *   node scripts/demo-store/import.mjs            # everything
 *   node scripts/demo-store/import.mjs products   # one step: files, products,
 *                                                 # collections, pages, blog, menus
 */
import { readFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const API_VERSION = '2025-10';

// --- env -------------------------------------------------------------------
const envFile = join(here, '.env');
if (existsSync(envFile)) {
  for (const line of readFileSync(envFile, 'utf8').split('\n')) {
    const m = line.match(/^\s*([A-Z_]+)\s*=\s*(.*?)\s*$/);
    if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^["']|["']$/g, '');
  }
}
const store = (process.env.SHOPIFY_STORE || '').replace(/^https?:\/\//, '').replace(/\/.*$/, '');
if (!store.endsWith('.myshopify.com')) fail('Set SHOPIFY_STORE=<handle>.myshopify.com in scripts/demo-store/.env');

async function getToken() {
  if (process.env.SHOPIFY_ADMIN_TOKEN) return process.env.SHOPIFY_ADMIN_TOKEN;
  const id = process.env.SHOPIFY_CLIENT_ID;
  const secret = process.env.SHOPIFY_CLIENT_SECRET;
  if (!id || !secret) fail('Set SHOPIFY_ADMIN_TOKEN, or SHOPIFY_CLIENT_ID + SHOPIFY_CLIENT_SECRET, in scripts/demo-store/.env');
  const res = await fetch(`https://${store}/admin/oauth/access_token`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ grant_type: 'client_credentials', client_id: id, client_secret: secret }),
  });
  const body = await res.text();
  if (!res.ok) fail(`Getting an access token failed (${res.status}). Is the app installed on ${store}, and is the store in the app's organization?\n${body.slice(0, 400)}`);
  const json = JSON.parse(body);
  console.log(`Access token received (scopes: ${json.scope}).`);
  return json.access_token;
}

let token;
async function gql(query, variables = {}) {
  for (let attempt = 0; attempt < 5; attempt++) {
    const res = await fetch(`https://${store}/admin/api/${API_VERSION}/graphql.json`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': token },
      body: JSON.stringify({ query, variables }),
    });
    if (res.status === 429 || res.status >= 500) { await sleep(2000 * (attempt + 1)); continue; }
    const json = await res.json();
    if (json.errors) {
      if (JSON.stringify(json.errors).includes('THROTTLED')) { await sleep(2000 * (attempt + 1)); continue; }
      throw new Error(JSON.stringify(json.errors, null, 2));
    }
    return json.data;
  }
  throw new Error('Gave up after repeated throttling');
}
function userErrors(result, label) {
  const errs = result?.userErrors || [];
  if (errs.length) console.warn(`  ! ${label}: ${errs.map((e) => `${(e.field || []).join('.')} ${e.message}`).join('; ')}`);
  return errs.length === 0;
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function fail(msg) { console.error(msg); process.exit(1); }

const content = JSON.parse(readFileSync(join(here, 'content.json'), 'utf8'));

// --- publications ------------------------------------------------------------
let onlineStoreId;
async function publish(id) {
  if (!onlineStoreId) {
    const d = await gql(`{ publications(first: 20) { nodes { id name } } }`);
    onlineStoreId = d.publications.nodes.find((p) => p.name === 'Online Store')?.id;
    if (!onlineStoreId) { console.warn('  ! No "Online Store" sales channel found; items stay unpublished.'); onlineStoreId = 'none'; }
  }
  if (onlineStoreId === 'none') return;
  const d = await gql(
    `mutation($id: ID!, $input: [PublicationInput!]!) { publishablePublish(id: $id, input: $input) { userErrors { field message } } }`,
    { id, input: [{ publicationId: onlineStoreId }] },
  );
  userErrors(d.publishablePublish, `publish ${id}`);
}

// --- files ---------------------------------------------------------------------
async function importFiles() {
  console.log(`\nFiles (${content.files.length}) — the homepage, header and footer images`);
  for (const f of content.files) {
    const stem = f.filename.replace(/\.[a-z]+$/i, '');
    const found = await gql(`query($q: String!) { files(first: 10, query: $q) { nodes { ... on MediaImage { id image { url } } } } }`, { q: `filename:${stem}` });
    // Shopify often stores an uploaded .png / .webp as .jpg, so match the name without its extension.
    const sameStem = (n) => (n.image?.url || '').split('?')[0].split('/').pop().replace(/\.[a-z]+$/i, '') === stem;
    if (found.files.nodes.some(sameStem)) { console.log(`  = ${f.filename}`); continue; }
    const d = await gql(
      `mutation($files: [FileCreateInput!]!) { fileCreate(files: $files) { files { id } userErrors { field message } } }`,
      { files: [{ originalSource: f.src, filename: f.filename, contentType: 'IMAGE', alt: '', duplicateResolutionMode: 'RAISE_ERROR' }] },
    );
    if (userErrors(d.fileCreate, f.filename)) console.log(`  + ${f.filename}`);
  }
}

// --- products ------------------------------------------------------------------
async function importProducts() {
  console.log(`\nProducts (${content.products.length})`);
  for (const p of content.products) {
    const existing = await gql(`query($h: String!) { productByIdentifier(identifier: { handle: $h }) { id mediaCount { count } } }`, { h: p.handle });
    const hasMedia = (existing.productByIdentifier?.mediaCount?.count || 0) > 0;
    const input = {
      handle: p.handle,
      title: p.title,
      descriptionHtml: p.body_html,
      vendor: p.vendor || 'Beausial',
      productType: p.product_type || '',
      tags: p.tags,
      status: 'ACTIVE',
      productOptions: p.options.map((o) => ({ name: o.name, values: o.values.map((v) => ({ name: v })) })),
      variants: p.variants.map((v) => ({
        optionValues: p.options.map((o, i) => ({ optionName: o.name, name: v.options[i] })),
        price: v.price,
        compareAtPrice: v.compare_at_price || null,
        taxable: v.taxable,
        inventoryPolicy: 'CONTINUE',
        inventoryItem: {
          sku: v.sku || null,
          requiresShipping: v.requires_shipping,
          measurement: v.grams ? { weight: { value: v.grams, unit: 'GRAMS' } } : undefined,
        },
      })),
    };
    if (!hasMedia) input.files = p.images.map((i) => ({ originalSource: i.src, alt: i.alt, contentType: 'IMAGE' }));
    const d = await gql(
      `mutation($input: ProductSetInput!, $identifier: ProductSetIdentifiers) {
        productSet(input: $input, identifier: $identifier, synchronous: true) { product { id } userErrors { field message } }
      }`,
      { input, identifier: existing.productByIdentifier ? { handle: p.handle } : null },
    );
    if (!userErrors(d.productSet, p.handle)) continue;
    await publish(d.productSet.product.id);
    console.log(`  ${existing.productByIdentifier ? '~' : '+'} ${p.title}${hasMedia ? '' : ` (${p.images.length} images)`}`);
  }
}

async function productIds(handles) {
  const ids = [];
  for (const h of handles) {
    const d = await gql(`query($h: String!) { productByIdentifier(identifier: { handle: $h }) { id } }`, { h });
    if (d.productByIdentifier) ids.push(d.productByIdentifier.id);
    else console.warn(`  ! product ${h} not found (run the products step first)`);
  }
  return ids;
}

// --- collections ---------------------------------------------------------------
async function importCollections() {
  console.log(`\nCollections (${content.collections.length})`);
  for (const c of content.collections) {
    const ids = await productIds(c.products);
    const existing = await gql(`query($h: String!) { collectionByIdentifier(identifier: { handle: $h }) { id } }`, { h: c.handle });
    let id = existing.collectionByIdentifier?.id;
    // MANUAL + the live order below, so product lists show the same products as beausial.com.
    const input = { title: c.title, handle: c.handle, descriptionHtml: c.description || '', sortOrder: 'MANUAL' };
    if (c.image) input.image = { src: c.image, altText: c.title };
    if (id) {
      const d = await gql(`mutation($input: CollectionInput!) { collectionUpdate(input: $input) { collection { id } userErrors { field message } } }`, { input: { ...input, id } });
      userErrors(d.collectionUpdate, c.handle);
      // Add any product not in it yet (adding one already there is an error, so check first).
      const cur = await gql(`query($id: ID!) { collection(id: $id) { products(first: 100) { nodes { id } } } }`, { id });
      const missing = ids.filter((pid) => !cur.collection.products.nodes.some((n) => n.id === pid));
      if (missing.length) {
        const a = await gql(`mutation($id: ID!, $p: [ID!]!) { collectionAddProducts(id: $id, productIds: $p) { userErrors { field message } } }`, { id, p: missing });
        userErrors(a.collectionAddProducts, `${c.handle} products`);
      }
      console.log(`  ~ ${c.title} (${ids.length} products)`);
    } else {
      const d = await gql(`mutation($input: CollectionInput!) { collectionCreate(input: $input) { collection { id } userErrors { field message } } }`, { input: { ...input, products: ids } });
      if (!userErrors(d.collectionCreate, c.handle)) continue;
      id = d.collectionCreate.collection.id;
      console.log(`  + ${c.title} (${ids.length} products)`);
    }
    if (ids.length > 1) {
      const moves = ids.map((pid, i) => ({ id: pid, newPosition: String(i) }));
      const r = await gql(`mutation($id: ID!, $moves: [MoveInput!]!) { collectionReorderProducts(id: $id, moves: $moves) { userErrors { field message } } }`, { id, moves });
      userErrors(r.collectionReorderProducts, `${c.handle} order`);
    }
    await publish(id);
  }
}

// --- policies -------------------------------------------------------------------
async function importPolicies() {
  const entries = Object.entries(content.policies || {});
  console.log(`\nPolicies (${entries.length})`);
  for (const [type, body] of entries) {
    const d = await gql(`mutation($p: ShopPolicyInput!) { shopPolicyUpdate(shopPolicy: $p) { shopPolicy { id } userErrors { field message } } }`, { p: { type, body } });
    if (userErrors(d.shopPolicyUpdate, type)) console.log(`  ~ ${type}`);
  }
}

// --- menus ---------------------------------------------------------------------
// Rebuilt from the live store's header / footer links (content.menus).
async function menuItem({ title, url }) {
  const it = { title, items: [] };
  const m = url.match(/^\/(collections|products)\/([^/?#]+)/);
  if (m) {
    const kind = m[1] === 'collections' ? 'collection' : 'product';
    const q = kind === 'collection'
      ? `query($h: String!) { r: collectionByIdentifier(identifier: { handle: $h }) { id } }`
      : `query($h: String!) { r: productByIdentifier(identifier: { handle: $h }) { id } }`;
    const d = await gql(q, { h: m[2] });
    if (!d.r) { console.warn(`  ! ${kind} ${m[2]} not found; menu link "${title}" skipped`); return null; }
    return { ...it, type: kind.toUpperCase(), resourceId: d.r.id };
  }
  if (url === '/collections/all') return { ...it, type: 'CATALOG' };
  return { ...it, type: 'HTTP', url };
}

async function upsertMenu(handle, title, items) {
  const f = await gql(`{ menus(first: 50) { nodes { id handle } } }`);
  const menu = f.menus.nodes.find((m) => m.handle === handle);
  if (menu) {
    const d = await gql(`mutation($id: ID!, $title: String!, $handle: String, $items: [MenuItemUpdateInput!]!) { menuUpdate(id: $id, title: $title, handle: $handle, items: $items) { menu { id } userErrors { field message } } }`, { id: menu.id, title, handle, items });
    if (userErrors(d.menuUpdate, handle)) console.log(`  ~ ${title} (${items.length} links)`);
  } else {
    const d = await gql(`mutation($title: String!, $handle: String!, $items: [MenuItemCreateInput!]!) { menuCreate(title: $title, handle: $handle, items: $items) { menu { id } userErrors { field message } } }`, { title, handle, items });
    if (userErrors(d.menuCreate, handle)) console.log(`  + ${title} (${items.length} links)`);
  }
}

// Demo store only: the "Live theme vs proposed theme" page (template page.compare),
// linked first in the main menu; the theme shows that link as a red pill.
const COMPARE_PAGE = { handle: 'theme-comparison', title: 'Theme Comparison', templateSuffix: 'compare' };

async function importComparePage() {
  console.log('\nComparison page');
  const found = await gql(`query($q: String!) { pages(first: 1, query: $q) { nodes { id handle } } }`, { q: `handle:${COMPARE_PAGE.handle}` });
  const page = found.pages.nodes.find((n) => n.handle === COMPARE_PAGE.handle);
  const input = { title: COMPARE_PAGE.title, handle: COMPARE_PAGE.handle, templateSuffix: COMPARE_PAGE.templateSuffix, body: '', isPublished: true };
  if (page) {
    const d = await gql(`mutation($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) { page { id } userErrors { field message } } }`, { id: page.id, page: input });
    if (userErrors(d.pageUpdate, COMPARE_PAGE.handle)) console.log(`  ~ /pages/${COMPARE_PAGE.handle}`);
  } else {
    const d = await gql(`mutation($page: PageCreateInput!) { pageCreate(page: $page) { page { id } userErrors { field message } } }`, { page: input });
    if (userErrors(d.pageCreate, COMPARE_PAGE.handle)) console.log(`  + /pages/${COMPARE_PAGE.handle}`);
  }
}

async function importMenus() {
  console.log('\nMenus');
  for (const [handle, menu] of Object.entries(content.menus || {})) {
    const items = [];
    if (handle === 'main-menu') {
      const p = await gql(`query($q: String!) { pages(first: 1, query: $q) { nodes { id handle } } }`, { q: `handle:${COMPARE_PAGE.handle}` });
      const id = p.pages.nodes.find((n) => n.handle === COMPARE_PAGE.handle)?.id;
      if (id) items.push({ title: COMPARE_PAGE.title, type: 'PAGE', resourceId: id, items: [] });
    }
    for (const link of menu.items) {
      const it = await menuItem(link);
      if (it) items.push(it);
    }
    await upsertMenu(handle, menu.title, items);
  }
}

// --- run -------------------------------------------------------------------------
const steps = { files: importFiles, products: importProducts, collections: importCollections, policies: importPolicies, 'compare-page': importComparePage, menus: importMenus };
const only = process.argv[2];
if (only && !steps[only]) fail(`Unknown step "${only}". Steps: ${Object.keys(steps).join(', ')}`);
token = await getToken();
const shop = await gql(`{ shop { name myshopifyDomain currencyCode } }`);
console.log(`Importing into ${shop.shop.name} (${shop.shop.myshopifyDomain})`);
if (shop.shop.currencyCode !== content.shop.currency) {
  console.warn(`  ! Store currency is ${shop.shop.currencyCode}; beausial.com prices are ${content.shop.currency}. Change it in Settings → Store details so prices match.`);
}
for (const [name, fn] of Object.entries(steps)) {
  if (!only || only === name) await fn();
}
console.log('\nDone.');
