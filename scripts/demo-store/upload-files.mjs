#!/usr/bin/env node
/**
 * Uploads local images to the demo store's Files (staged upload), skipping any whose
 * name (without extension) is already there, and prints the stored filename of each
 * so the theme can reference it as shopify://shop_images/<stored name>.
 *   node scripts/demo-store/upload-files.mjs path/to/a.jpg path/to/b.png
 */
import { readFileSync, statSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const env = Object.fromEntries(readFileSync(join(here, '.env'), 'utf8').split('\n').map((l) => l.match(/^\s*([A-Z_]+)\s*=\s*(.*?)\s*$/)).filter(Boolean).map((m) => [m[1], m[2]]));
const store = env.SHOPIFY_STORE.replace(/^https?:\/\//, '').replace(/\/.*$/, '');
const tok = env.SHOPIFY_ADMIN_TOKEN || (await (await fetch(`https://${store}/admin/oauth/access_token`, { method: 'POST', body: new URLSearchParams({ grant_type: 'client_credentials', client_id: env.SHOPIFY_CLIENT_ID, client_secret: env.SHOPIFY_CLIENT_SECRET }) })).json()).access_token;
const gql = async (query, variables) => {
  const j = await (await fetch(`https://${store}/admin/api/2025-10/graphql.json`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': tok }, body: JSON.stringify({ query, variables }) })).json();
  if (j.errors) throw new Error(JSON.stringify(j.errors));
  return j.data;
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const storedName = (url) => (url || '').split('?')[0].split('/').pop();

async function findStored(stem) {
  const d = await gql(`query($q: String!) { files(first: 10, query: $q) { nodes { ... on MediaImage { fileStatus image { url } } } } }`, { q: `filename:${stem}` });
  return d.files.nodes.map((n) => storedName(n.image?.url)).find((n) => n && n.replace(/\.[a-z]+$/i, '') === stem);
}

const out = {};
for (const path of process.argv.slice(2)) {
  const filename = basename(path);
  const stem = filename.replace(/\.[a-z]+$/i, '');
  const existing = await findStored(stem);
  if (existing) { out[filename] = existing; continue; }
  const mime = /\.png$/i.test(filename) ? 'image/png' : /\.webp$/i.test(filename) ? 'image/webp' : 'image/jpeg';
  const staged = await gql(
    `mutation($input: [StagedUploadInput!]!) { stagedUploadsCreate(input: $input) { stagedTargets { url resourceUrl parameters { name value } } userErrors { message } } }`,
    { input: [{ filename, mimeType: mime, resource: 'FILE', httpMethod: 'POST', fileSize: String(statSync(path).size) }] },
  );
  const target = staged.stagedUploadsCreate.stagedTargets[0];
  const form = new FormData();
  for (const p of target.parameters) form.append(p.name, p.value);
  form.append('file', new Blob([readFileSync(path)], { type: mime }), filename);
  const up = await fetch(target.url, { method: 'POST', body: form });
  if (!up.ok) throw new Error(`upload ${filename}: ${up.status}`);
  const c = await gql(
    `mutation($files: [FileCreateInput!]!) { fileCreate(files: $files) { files { id } userErrors { message } } }`,
    { files: [{ originalSource: target.resourceUrl, filename, contentType: 'IMAGE', alt: '' }] },
  );
  if (c.fileCreate.userErrors.length) throw new Error(`${filename}: ${c.fileCreate.userErrors[0].message}`);
  // wait until processed so the stored name (often .jpg) is known
  let name;
  for (let i = 0; i < 20 && !name; i++) { await sleep(1500); name = await findStored(stem); }
  out[filename] = name || filename;
}
console.log(JSON.stringify(out, null, 2));
