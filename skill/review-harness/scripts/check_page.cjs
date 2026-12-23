#!/usr/bin/env node
// Review page QA: real-browser checks for the review-harness design contract.
// Usage: node quality_check.cjs <page.html> [--pdf <file.pdf>] [--shots <dir>] [--json <out.json>]
// Exit 0 if all critical checks pass, 1 otherwise.
const fs = require('fs');
const path = require('path');
const http = require('http');

const argv = process.argv.slice(2);
const pageArg = argv.find(a => !a.startsWith('--') && !['--pdf', '--shots', '--json'].includes(argv[argv.indexOf(a) - 1]));
const opt = (f) => { const i = argv.indexOf(f); return i >= 0 ? argv[i + 1] : null; };
if (!pageArg) { console.error('usage: node quality_check.cjs <page.html> [--pdf <file.pdf>] [--shots <dir>] [--json <out.json>]'); process.exit(2); }
const pagePath = path.resolve(pageArg);
const pdfPath = opt('--pdf') ? path.resolve(opt('--pdf')) : null;
const shotsDir = opt('--shots') ? path.resolve(opt('--shots')) : null;
const jsonOut = opt('--json') ? path.resolve(opt('--json')) : null;
const CHROME = process.env.CHROME_EXE || 'D:/devcache/ms-playwright/chromium-1248/chrome-win64/chrome.exe';
const PW = process.env.PLAYWRIGHT_PATH || path.join(process.env.LOCALAPPDATA || '', 'GeminiBridge/mcp/node_modules/playwright');

function serveDir(root) {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(root)) { res.writeHead(403); res.end(); return; }
      fs.readFile(p, (err, buf) => {
        if (err) { res.writeHead(404); res.end('not found'); return; }
        const ext = path.extname(p).toLowerCase();
        const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.pdf': 'application/pdf', '.png': 'image/png', '.svg': 'image/svg+xml' };
        res.writeHead(200, { 'Content-Type': types[ext] || 'application/octet-stream' });
        res.end(buf);
      });
    });
    server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port }));
  });
}

(async () => {
  const { chromium } = require(fs.existsSync(PW) ? PW : 'playwright');
  const root = path.dirname(pagePath);
  const { server, port } = await serveDir(root);
  const url = `http://127.0.0.1:${port}/${path.basename(pagePath)}`;
  const browser = await chromium.launch({ executablePath: fs.existsSync(CHROME) ? CHROME : undefined, headless: true, args: ['--no-sandbox'] });
  const result = { page: pagePath, url, checks: {}, metrics: {}, consoleErrors: [], pageErrors: [], badResponses: [], pass: true };
  const fail = (k, msg) => { result.checks[k] = { ok: false, msg }; result.pass = false; };
  const ok = (k, msg) => { result.checks[k] = { ok: true, msg: msg || '' }; };
  try {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const page = await ctx.newPage();
    page.on('console', m => { if (m.type() === 'error') result.consoleErrors.push(m.text()); });
    page.on('response', r => { if (r.status() >= 400) result.badResponses.push(r.status() + ' ' + r.url()); });
    page.on('pageerror', e => result.pageErrors.push(String(e)));
    await page.goto(url, { waitUntil: 'load', timeout: 60000 });
    await page.waitForTimeout(1500);
    // MathJax: wait up to 25s for it to finish (CDN may be slow)
    const before = await page.evaluate(() => ({ hasMathJax: !!window.MathJax, mjx: document.querySelectorAll('mjx-container').length, rawDollar: (document.body.innerText.match(/\$[^$\n]{1,80}\$/g) || []).length }));
    if (before.hasMathJax) await page.waitForFunction(() => (document.querySelectorAll('mjx-container').length > 0) || !window.MathJax?.startup?.promise, { timeout: 25000 }).catch(() => {});
    await page.waitForTimeout(1200);
    if (shotsDir) { fs.mkdirSync(shotsDir, { recursive: true }); await page.screenshot({ path: path.join(shotsDir, 'desktop_top.png') }); }

    const m = await page.evaluate(() => {
      const cs = (el) => el ? getComputedStyle(el) : null;
      const body = cs(document.body), h1 = cs(document.querySelector('h1'));
      const ans = [...document.querySelectorAll('.ans')];
      const inel = [...document.querySelectorAll('.in-el')];
      const prompts = [...document.querySelectorAll('.prompt')];
      const visible = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && +s.opacity > 0.05; };
      const mjx = document.querySelectorAll('mjx-container');
      const sections = [...document.querySelectorAll('section.beat')];
      const h2s = [...document.querySelectorAll('h2')].map(x => x.innerText.trim()).filter(Boolean);
      return {
        title: document.title, lang: document.documentElement.lang,
        bodyFont: body?.fontFamily, bodySize: body?.fontSize, h1Font: h1?.fontFamily, h1Size: h1?.fontSize,
        beats: sections.length, h2s: h2s.slice(0, 20),
        ansTotal: ans.length, ansShown: ans.filter(a => a.classList.contains('shown')).length,
        ansVisible: ans.filter(visible).length,
        ansInnerOn: ans.reduce((n, a) => n + a.querySelectorAll('.in-el.on').length, 0),
        promptTotal: prompts.length, promptVisible: prompts.filter(visible).length,
        inelTotal: inel.length, inelOn: inel.filter(e => e.classList.contains('on')).length,
        mjx: mjx.length, mjxDisplay: [...mjx].filter(x => x.getAttribute('display') === 'true').length,
        widgets: document.querySelectorAll('.widget, [data-widget]').length,
        tables: document.querySelectorAll('table').length,
        textLen: document.body.innerText.length,
        scrollH: document.documentElement.scrollHeight,
        overflowDesktop: document.documentElement.scrollWidth - window.innerWidth,
        links: [...document.querySelectorAll('a')].slice(0, 12).map(a => a.getAttribute('href')),
        hasToc: !!document.querySelector('.toc'), hasPdfLink: /\\.pdf|Download PDF/i.test(document.body.innerText),
      };
    });
    result.metrics.desktop = m;

    // Font check
    if (/Times New Roman/i.test(m.bodyFont || '') && /Times New Roman/i.test(m.h1Font || '')) ok('typography', `body ${m.bodyFont} ${m.bodySize}`);
    else fail('typography', `body=${m.bodyFont} h1=${m.h1Font}`);

    // MathJax present & rendered when the page has math
    if (m.mjx > 0 || before.rawDollar === 0) ok('mathjax', `mjx=${m.mjx} display=${m.mjxDisplay} raw$=${before.rawDollar}`);
    else fail('mathjax', `no mjx-container and raw $ leftovers=${before.rawDollar} (MathJax may not have loaded)`);

    // Structure basics
    if (m.beats >= 3) ok('structure', `beats=${m.beats} h2s=${m.h2s.length} text=${m.textLen} chars`);
    else fail('structure', `too few beat sections (${m.beats})`);

    // Desktop overflow
    if (m.overflowDesktop <= 1) ok('overflow_desktop', `overflow=${m.overflowDesktop}px`);
    else fail('overflow_desktop', `scrollWidth exceeds viewport by ${m.overflowDesktop}px`);

    // Question-first: answers hidden or not yet revealed at top; revealed after scrolling
    if (m.ansTotal > 0 && m.ansShown === 0 && m.ansInnerOn === 0) ok('question_first_initial', `0/${m.ansTotal} answers revealed before scrolling`);
    else if (m.ansTotal === 0) ok('question_first_initial', 'no .ans blocks detected (N/A)');
    else fail('question_first_initial', `answers already revealed before scrolling: shown=${m.ansShown}/${m.ansTotal} innerOn=${m.ansInnerOn}`);

    // Scroll to the bottom in steps (so IntersectionObserver / scroll handlers all fire), then check reveals
    for (let i = 0; i < 90; i++) {
      const atBottom = await page.evaluate(() => window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 4);
      if (atBottom) break;
      await page.mouse.wheel(0, 900); await page.waitForTimeout(220);
    }
    await page.waitForTimeout(1800);
    const after = await page.evaluate(() => ({
      ansTotal: document.querySelectorAll('.ans').length,
      ansShown: document.querySelectorAll('.ans.shown').length,
      ansInnerOn: [...document.querySelectorAll('.ans')].reduce((n,a)=>n+a.querySelectorAll('.in-el.on').length,0),
      inelTotal: document.querySelectorAll('.in-el').length,
      inelOn: document.querySelectorAll('.in-el.on').length,
      scrollY: window.scrollY,
    }));
    result.metrics.afterScroll = after;
    if (after.ansTotal > 0) {
      if (after.ansShown === after.ansTotal) ok('question_first_reveal', `${after.ansShown}/${after.ansTotal} shown after scroll`);
      else fail('question_first_reveal', `${after.ansShown}/${after.ansTotal} shown after scrolling to bottom`);
    } else ok('question_first_reveal', 'no .ans blocks (N/A)');
    if (after.inelTotal > 0 && after.inelOn === 0) fail('reveal_progress', 'no .in-el ever got .on after scrolling');
    else ok('reveal_progress', `${after.inelOn}/${after.inelTotal} revealed`);
    if (shotsDir) { await page.screenshot({ path: path.join(shotsDir, 'desktop_bottom.png') }); }

    // Widget smoke: exercise every widget's controls (ranges to min/mid/max, buttons clicked); must not throw and should re-render
    const ws = await page.evaluate(async () => {
      const sleep = (ms) => new Promise(r => setTimeout(r, ms));
      const ws = [...document.querySelectorAll('.widget')].filter(w => !(w.parentElement && w.parentElement.closest('.widget')));
      let inputs = 0, buttons = 0, changed = 0; const errors = [];
      for (const w of ws) {
        const snap = () => (w.innerText || '').replace(/\s+/g, ' ').trim();
        const before = snap();
        try {
          for (const el of w.querySelectorAll('input[type=range]')) {
            inputs++;
            const lo = el.min === '' ? 0 : +el.min, hi = el.max === '' ? 100 : +el.max;
            for (const v of [lo, Math.round((lo + hi) / 2), hi]) {
              el.value = String(v);
              el.dispatchEvent(new Event('input', { bubbles: true }));
              el.dispatchEvent(new Event('change', { bubbles: true }));
              await sleep(15);
            }
          }
          for (const el of w.querySelectorAll('input:not([type=range]), select')) {
            inputs++;
            el.dispatchEvent(new Event('input', { bubbles: true }));
            el.dispatchEvent(new Event('change', { bubbles: true }));
          }
          for (const el of w.querySelectorAll('button, [role=button]')) { buttons++; el.click(); await sleep(25); }
          await sleep(80);
          if (snap() !== before) changed++;
        } catch (e) { errors.push(String(e)); }
      }
      return { widgets: ws.length, inputs, buttons, changed, errors };
    });
    result.metrics.widgetSmoke = ws;
    if (ws.widgets === 0) ok('widgets_smoke', 'no .widget elements (N/A)');
    else if (ws.errors.length === 0) ok('widgets_smoke', `${ws.widgets} widgets, ${ws.inputs} inputs, ${ws.buttons} buttons exercised, ${ws.changed} re-rendered, no errors`);
    else fail('widgets_smoke', `${ws.widgets} widgets, errors: ${ws.errors.slice(0, 3).join(' | ').slice(0, 250)}`);

    // Mobile 390px overflow + font
    await page.setViewportSize({ width: 390, height: 844 });
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.waitForTimeout(900);
    const mob = await page.evaluate(() => ({
      overflow: document.documentElement.scrollWidth - window.innerWidth,
      bodyFont: getComputedStyle(document.body).fontFamily,
      bodySize: getComputedStyle(document.body).fontSize,
      mjx: document.querySelectorAll('mjx-container').length,
      wide: [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.width > window.innerWidth + 2 && getComputedStyle(e).position !== 'fixed'; }).slice(0, 5).map(e => e.tagName + '.' + (e.className || '').toString().slice(0, 40)),
    }));
    result.metrics.mobile = mob;
    if (mob.overflow <= 1) ok('overflow_mobile', `overflow=${mob.overflow}px`);
    else fail('overflow_mobile', `page scrollWidth exceeds 390px by ${mob.overflow}px; wide elements: ${JSON.stringify(mob.wide)}`);
    if (shotsDir) { await page.screenshot({ path: path.join(shotsDir, 'mobile_top.png'), fullPage: false }); }

    // Console / page errors
    const realBad = result.badResponses.filter(u => !/favicon\.ico/i.test(u));
    const errs = result.consoleErrors.filter(e => !(/Failed to load resource/i.test(e) && realBad.length === 0));
    if (result.pageErrors.length === 0 && errs.length === 0 && realBad.length === 0) ok('js_errors', 'none');
    else fail('js_errors', `pageErrors=${result.pageErrors.length} consoleErrors=${errs.length} badResponses=${realBad.length}: ${(result.pageErrors.concat(errs, realBad)).slice(0, 3).join(' | ').slice(0, 300)}`);

    // Placeholder scan
    const txt = await page.evaluate(() => document.body.innerText);
    const ph = ['TODO', 'TBD', 'Lorem ipsum', 'PLACEHOLDER', 'placeholder text'].filter(w => txt.includes(w));
    if (ph.length === 0) ok('placeholders', 'none');
    else fail('placeholders', `found ${ph.join(', ')}`);

    // PDF sanity
    if (pdfPath) {
      if (!fs.existsSync(pdfPath)) fail('pdf', 'missing ' + pdfPath);
      else {
        const st = fs.statSync(pdfPath);
        const head = fs.readFileSync(pdfPath).slice(0, 5).toString();
        if (st.size > 10000 && head === '%PDF-') ok('pdf', `${(st.size / 1024).toFixed(0)} KB, header ok`);
        else fail('pdf', `size=${st.size} header=${head}`);
      }
    }
  } catch (e) {
    fail('runtime', String(e && e.stack || e));
  } finally {
    await browser.close().catch(() => {});
    server.close();
  }
  if (jsonOut) { fs.mkdirSync(path.dirname(jsonOut), { recursive: true }); fs.writeFileSync(jsonOut, JSON.stringify(result, null, 2)); }
  console.log(JSON.stringify({ pass: result.pass, checks: result.checks, metrics: { desktop: result.metrics.desktop, afterScroll: result.metrics.afterScroll, widgetSmoke: result.metrics.widgetSmoke, mobile: result.metrics.mobile }, consoleErrors: result.consoleErrors.slice(0, 5), pageErrors: result.pageErrors.slice(0, 5), badResponses: result.badResponses.slice(0, 5) }, null, 2));
  process.exit(result.pass ? 0 : 1);
})();
