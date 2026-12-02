#!/usr/bin/env node
/**
 * Shopify often stores an uploaded .png / .webp as .jpg, so the theme must reference the
 * name the store actually kept. Writes tools/file-names.json: { "<original filename>":
 * "<stored filename>" } for every file in content.json; build_templates.py uses it.
 *   node scripts/demo-store/file-names.mjs
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const env = Object.fromEntries(readFileSync(join(here, '.env'), 'utf8').split('\n').map((l) => l.match(/^\s*([A-Z_]+)\s*=\s*(.*?)\s*$/)).filter(Boolean).map((m) => [m[1], m[2]]));
const store = env.SHOPIFY_STORE.replace(/^https?:\/\//, '').replace(/\/.*$/, '');
const tok = env.SHOPIFY_ADMIN_TOKEN || (await (await fetch(`https://${store}/admin/oauth/access_token`, { method: 'POST', body: new URLSearchParams({ grant_type: 'client_credentials', client_id: env.SHOPIFY_CLIENT_ID, client_secret: env.SHOPIFY_CLIENT_SECRET }) })).json()).access_token;
const gql = async (query, variables) => (await (await fetch(`https://${store}/admin/api/2025-10/graphql.json`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': tok }, body: JSON.stringify({ query, variables }) })).json()).data;

const content = JSON.parse(readFileSync(join(here, 'content.json'), 'utf8'));
const map = {};
for (const f of content.files) {
  const stem = f.filename.replace(/\.[a-z]+$/i, '');
  const d = await gql(`query($q: String!) { files(first: 10, query: $q) { nodes { ... on MediaImage { image { url } } } } }`, { q: `filename:${stem}` });
  const names = d.files.nodes.map((n) => (n.image?.url || '').split('?')[0].split('/').pop()).filter((n) => n.replace(/\.[a-z]+$/i, '') === stem);
  if (names.length) map[f.filename] = names[0];
  else console.warn(`  ! ${f.filename} not in the store (run import.mjs files)`);
}
const out = join(here, '..', '..', 'tools', 'file-names.json');
writeFileSync(out, JSON.stringify(map, null, 2) + '\n');
console.log(`Wrote ${out}: ${Object.keys(map).length} files, ${Object.entries(map).filter(([a, b]) => a !== b).length} renamed by Shopify`);
