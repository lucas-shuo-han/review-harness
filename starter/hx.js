#!/usr/bin/env node
// review-harness CLI. Talks to the dedicated Chrome (CDP 9222, already signed in to ChatGPT).
//   node hx.js status
//   node hx.js add <ID> "<topic>"              -> planned entry
//   node hx.js dispatch <ID>                   -> new chat, title "[ID] topic", sends work-orders/<ID>.md
//   node hx.js link <ID> <chat_url>            -> attach an existing chat
//   node hx.js archive <ID|all>                -> raw/<ID>.md + raw/<ID>.json (lossless, never shrinks)
const fs = require('fs'), path = require('path');
const ROOT = __dirname, DB = path.join(ROOT, 'sessions.json');
const PW = process.env.PLAYWRIGHT_PATH || path.join(process.env.LOCALAPPDATA || '', 'GeminiBridge/mcp/node_modules/playwright');
const load = () => JSON.parse(fs.readFileSync(DB, 'utf8'));
const save = d => fs.writeFileSync(DB, JSON.stringify(d, null, 2) + '\n');
const find = (d, id) => d.sessions.find(s => s.id === id) || die('unknown id ' + id);
function die(m) { console.error(m); process.exit(1); }
const cid = url => (url.match(/\/c\/([0-9a-f-]{36})/) || [])[1];

async function withChat(fn) {
  const { chromium } = require(fs.existsSync(PW) ? PW : 'playwright');
  const b = await chromium.connectOverCDP('http://127.0.0.1:9222');
  const page = await b.contexts()[0].newPage();
  try {
    await page.goto('https://chatgpt.com/', { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(2500); { const c = page.getByText('聊天', { exact: true }).first(); if (await c.count()) { await c.click(); await page.waitForTimeout(1500); } }
    await page.waitForTimeout(2500);
    return await fn(page);
  } finally { await page.close().catch(() => {}); await b.close().catch(() => {}); }
}
// fetch backend API inside the page (uses the logged-in session); retries on 429
const api = (page, url, opt = {}) => page.evaluate(async ({ url, opt }) => {
  const s = await (await fetch('/api/auth/session')).json();
  for (let i = 0; i < 5; i++) {
    const r = await fetch(url, { ...opt, headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + s.accessToken } });
    if (r.status === 429) { await new Promise(z => setTimeout(z, 15000)); continue; }
    if (!r.ok) return { __err: r.status };
    return await r.json();
  }
  return { __err: 429 };
}, { url, opt });

function render(conv, s) {
  // walk current branch root->leaf
  const chain = []; let n = conv.current_node;
  while (n) { chain.push(conv.mapping[n]); n = conv.mapping[n].parent; }
  chain.reverse();
  const out = [`# [${s.id}] ${s.topic}`, '', `- source: ${s.chat_url}`, `- archived: ${new Date().toISOString()}`, ''];
  let turns = 0;
  for (const node of chain) {
    const m = node.message; if (!m || !m.content) continue;
    const role = m.author.role; if (!['user', 'assistant'].includes(role)) continue;
    if (m.metadata && m.metadata.is_visually_hidden_from_conversation) continue;
    const ct = m.content.content_type;
    let body = '';
    if (ct === 'text' || ct === 'multimodal_text') body = (m.content.parts || []).map(p => typeof p === 'string' ? p : (p && p.asset_pointer ? `[attachment ${p.asset_pointer}]` : '')).join('\n');
    else if (ct === 'code') body = '```\n' + (m.content.text || '') + '\n```';
    else continue;
    const att = ((m.metadata || {}).attachments || []).map(a => `[file: ${a.name}]`).join(' ');
    if (!body.trim() && !att) continue;
    if (role === 'user') turns++;
    const t = m.create_time ? new Date(m.create_time * 1000).toISOString().slice(0, 16) : '';
    out.push(`## ${role === 'user' ? 'USER' : 'AI'} ${role === 'user' ? '#' + turns : ''} ${t}`.trim(), '', att, body.trim(), '');
  }
  return { md: out.join('\n'), turns };
}

async function main() {
  const [cmd, a, b] = process.argv.slice(2);
  const d = load();
  if (cmd === 'status' || !cmd) {
    for (const s of d.sessions) console.log(`${s.id.padEnd(10)} ${s.status.padEnd(10)} ${s.topic}  ${s.chat_url || ''}`);
    return;
  }
  if (cmd === 'add') {
    if (d.sessions.some(s => s.id === a)) die('exists');
    d.sessions.push({ id: a, topic: b || '', budget_minutes: 90, status: 'planned', chat_url: null, archive_path: null, output_path: null });
    save(d); return console.log('added', a);
  }
  const s = a === 'all' ? null : find(d, a);
  if (cmd === 'link') { s.chat_url = b; if (s.status === 'planned') s.status = 'dispatched'; save(d); return console.log('linked', a); }
  if (cmd === 'dispatch') {
    if (s.chat_url) die('already dispatched: ' + s.chat_url);
    const wo = path.join(ROOT, 'work-orders', a + '.md');
    if (!fs.existsSync(wo)) die('missing ' + wo);
    const text = fs.readFileSync(wo, 'utf8');
    const url = await withChat(async page => {
      const box = page.locator('div.ProseMirror[contenteditable=true]').first();
      await box.click();
      await page.evaluate(t => { const e = document.querySelector('div.ProseMirror[contenteditable=true]'); e.focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, t); }, text);
      await page.waitForTimeout(800);
      await page.locator('#composer-submit-button, button[aria-label="发送"], form button[aria-label="Send prompt"]').first().click();
      await page.waitForURL(/\/c\/[0-9a-f]{8}-[0-9a-f]{4}-/, { timeout: 90000 });
      const u = page.url(); await page.waitForTimeout(3000);
      await api(page, '/backend-api/conversation/' + cid(u), { method: 'PATCH', body: JSON.stringify({ title: `[${s.id}] ${s.topic}` }) });
      return u;
    });
    s.chat_url = url; s.status = 'dispatched'; save(d); return console.log('dispatched', a, url);
  }
  if (cmd === 'archive') {
    const list = a === 'all' ? d.sessions.filter(x => x.chat_url) : [s];
    await withChat(async page => {
      for (const x of list) {
        const conv = await api(page, '/backend-api/conversation/' + cid(x.chat_url));
        if (conv.__err) { console.log(x.id, 'FAILED', conv.__err); continue; }
        const { md, turns } = render(conv, x);
        const base = path.join(ROOT, 'raw', x.id);
        if (fs.existsSync(base + '.md') && fs.statSync(base + '.md').size > Buffer.byteLength(md) + 200) { const k = base + '.' + Date.now(); fs.renameSync(base + '.md', k + '.md'); fs.renameSync(base + '.json', k + '.json'); console.log(x.id, 'branch changed; old archive kept as', path.basename(k)); }
        fs.writeFileSync(base + '.json', JSON.stringify(conv));
        fs.writeFileSync(base + '.md', md);
        x.archive_path = 'raw/' + x.id + '.md';
        if (['planned', 'dispatched', 'studied'].includes(x.status)) x.status = 'archived';
        console.log(x.id, 'archived', turns, 'user turns', md.length, 'chars');
      }
    });
    save(d); return;
  }
  die('unknown command');
}
main().catch(e => die(e.stack));
