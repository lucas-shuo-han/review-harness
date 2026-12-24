// node wtext.cjs <widgets-dir> [W1.html ...] -> prints JSON { "W1": {"text": "<visible text at load>", "controls": "<input/button inventory>"}, ... }
// Used by pipe.widget_text() so content audits can read what a student actually sees in each widget without shipping 10K of JS per widget.
const fs = require('fs'), path = require('path');
const dir = process.argv[2];
const PW = process.env.PLAYWRIGHT_PATH || path.join(process.env.LOCALAPPDATA || '', 'GeminiBridge/mcp/node_modules/playwright');
const CHROME = process.env.CHROME_EXE || 'D:/devcache/ms-playwright/chromium-1248/chrome-win64/chrome.exe';
(async () => {
  const { chromium } = require(fs.existsSync(PW) ? PW : 'playwright');
  const browser = await chromium.launch({ executablePath: fs.existsSync(CHROME) ? CHROME : undefined, headless: true, args: ['--no-sandbox'] });
  const out = {};
  const names = process.argv.length > 3 ? process.argv.slice(3) : fs.readdirSync(dir);
  const files = names.filter(f => /^W\d+\.html$/.test(f)).sort((a, b) => parseInt(a.slice(1)) - parseInt(b.slice(1)));
  for (const f of files) {
    const html = fs.readFileSync(path.join(dir, f), 'utf8');
    const pg = await browser.newPage({ viewport: { width: 760, height: 480 } });
    await pg.setContent('<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0">' + html + '</body></html>', { waitUntil: 'load' });
    await pg.waitForTimeout(400);
    const r = await pg.evaluate(() => {
      const text = (document.body.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 1500);
      const ctrls = [...document.querySelectorAll('input, button, select')].map(e => {
        if (e.tagName === 'INPUT') {
          const ty = e.type || 'text';
          return 'input[' + ty + (ty === 'range' ? ' ' + e.min + '..' + e.max + ' step ' + (e.step || '1') : '') + ' value=' + e.value + ']';
        }
        return e.tagName.toLowerCase() + ':' + ((e.innerText || '').trim().slice(0, 30) || e.value || '');
      });
      return { text, controls: ctrls.join(' | ').slice(0, 800) };
    });
    out[f.replace(/\.html$/, '')] = r;
    await pg.close();
  }
  await browser.close();
  process.stdout.write(JSON.stringify(out));
})().catch(e => { console.error(String(e && e.stack || e)); process.exit(1); });
