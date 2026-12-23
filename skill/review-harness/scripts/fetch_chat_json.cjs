// One-off: fetch a full ChatGPT conversation JSON through the dedicated logged-in Chrome (CDP 9222).
// node fetch_chat_json.cjs <conversation-id> <out.json>
const fs = require('fs');
const path = require('path');
const PW = path.join(process.env.LOCALAPPDATA, 'GeminiBridge/mcp/node_modules/playwright');
const [cid, outFile] = process.argv.slice(2);
if (!cid || !outFile) { console.error('usage: node fetch_chat_json.cjs <conversation-id> <out.json>'); process.exit(1); }
(async () => {
  const { chromium } = require(PW);
  const b = await chromium.connectOverCDP('http://127.0.0.1:9222');
  const page = await b.contexts()[0].newPage();
  try {
    await page.goto('https://chatgpt.com/', { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(3000);
    const conv = await page.evaluate(async (cid) => {
      const s = await (await fetch('/api/auth/session')).json();
      for (let i = 0; i < 5; i++) {
        const r = await fetch('/backend-api/conversation/' + cid, { headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + s.accessToken } });
        if (r.status === 429) { await new Promise(z => setTimeout(z, 15000)); continue; }
        if (!r.ok) return { __err: r.status };
        return await r.json();
      }
      return { __err: 429 };
    }, cid);
    if (conv.__err) { console.error('FAILED', conv.__err); process.exitCode = 1; return; }
    fs.writeFileSync(outFile, JSON.stringify(conv));
    console.log('saved', outFile, 'nodes', Object.keys(conv.mapping || {}).length, 'current', conv.current_node);
  } finally { await page.close().catch(() => {}); await b.close().catch(() => {}); }
})().catch(e => { console.error(e.stack || e); process.exit(1); });
