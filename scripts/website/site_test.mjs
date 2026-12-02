// Browser test for the website in site/: opens it in headless Chrome and checks that it works.
//
//   python3 -I scripts/website/build_site.py      # site/data.json must exist first
//   node scripts/website/site_test.mjs            # needs Node 22+ and Google Chrome; no npm packages
//
// It serves site/ itself on a free port (no need to start a server, no browser cache),
// prints one line per check and exits with code 1 if any check fails.
// Screenshots go to a temporary folder (path printed at the end). See documentation/testing-the-site.md.
//
// Expected numbers are computed from site/data.json, so the checks still hold when tools are added.
// Environment: CHROME=<path to the Chrome binary> to use another browser build.

import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { mkdtempSync, readFileSync, writeFileSync, existsSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve, extname, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = resolve(dirname(fileURLToPath(import.meta.url)), '../../site');
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
// Columns build_site.py may publish (its COLUMNS allow-list). Anything else in data.json is a leak.
const ALLOWED_KEYS = ['id', 'name', 'main', 'tags', 'chat_category', 'company_url', 'product_url', 'pricing_url', 'freemium', 'trial', 'review', 'score', 'missing'];

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const results = [];
function check(name, ok, detail = '') {
  results.push(ok);
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail && !ok ? `  (${detail})` : ''}`);
}

// ---------- data.json checks (no browser needed) ----------

if (!existsSync(join(SITE, 'data.json'))) {
  console.error('site/data.json is missing. Run python3 -I scripts/website/build_site.py first.');
  process.exit(1);
}
const data = JSON.parse(readFileSync(join(SITE, 'data.json'), 'utf8'));
const tools = data.tools;
const N = tools.length;
const extraKeys = [...new Set(tools.flatMap((t) => Object.keys(t)))].filter((k) => !ALLOWED_KEYS.includes(k));
check('data.json only has published columns (no "Mentioned by")', extraKeys.length === 0, extraKeys.join(', '));
check('data.json count matches its tool list', data.count === N, `${data.count} vs ${N}`);
check('every tool has a completeness score from 0 to 5 in halves',
  tools.every((t) => t.score >= 0 && t.score <= 5 && Number.isInteger(t.score * 2) && Array.isArray(t.missing)));

const search = (t) => [t.name, t.main, t.chat_category, ...t.tags].join(' ').toLowerCase();
const expect = {
  clay: tools.filter((t) => search(t).includes('clay')).length,
  crm: tools.filter((t) => t.main === 'CRM').length,
  crmFreemiumYes: tools.filter((t) => t.main === 'CRM' && t.freemium === 'Yes').length,
  freemiumUnknown: tools.filter((t) => t.freemium === 'Unknown').length,
  aiAgents: tools.filter((t) => t.tags.includes('AI agents')).length,
  review: tools.filter((t) => t.review).length,
  fullScore: tools.filter((t) => t.score === 5).length,
};
const countText = (n) => (n === N ? `${n} tools` : `${n} of ${N} tools`);

// ---------- local server for site/ ----------

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png' };
const server = createServer((req, res) => {
  const path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const file = resolve(SITE, '.' + (path === '/' ? '/index.html' : path));
  if (!file.startsWith(SITE) || !existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
  res.end(readFileSync(file));
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}/`;

// ---------- headless Chrome over the DevTools protocol ----------

if (!existsSync(CHROME)) {
  console.error(`Chrome not found at ${CHROME}. Set CHROME=<path to the Chrome binary>.`);
  process.exit(1);
}
const profile = mkdtempSync(join(tmpdir(), 'gtm-site-test-profile-'));
const shots = mkdtempSync(join(tmpdir(), 'gtm-site-test-shots-'));
const chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--no-first-run', `--user-data-dir=${profile}`, '--remote-debugging-port=0', 'about:blank']);
let port;
for (let i = 0; i < 80 && !port; i++) {
  try { port = readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch { await sleep(250); }
}
const targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));

let msgId = 0;
const pending = new Map();
const pageErrors = [];
ws.addEventListener('message', (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') pageErrors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') pageErrors.push(m.params.args.map((a) => a.value ?? a.description).join(' '));
});
const send = (method, params = {}) => new Promise((r) => { const i = ++msgId; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (expr) => {
  const m = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (m.result.exceptionDetails) throw new Error(`${expr}\n  -> ${m.result.exceptionDetails.exception?.description}`);
  return m.result.result.value;
};
const viewport = (width, height) => send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
const systemTheme = (value) => send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value }] });
const shot = async (name) => writeFileSync(join(shots, `${name}.png`), Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).result.data, 'base64'));
// Wait until the page has loaded data.json and drawn the count.
const ready = async () => {
  for (let i = 0; i < 60; i++) {
    if (await ev(`/tools$/.test(document.getElementById('count')?.textContent || '') && !!document.querySelector('.tabulator-row, .tabulator-placeholder')`)) return;
    await sleep(100);
  }
  throw new Error('page did not finish loading');
};
const open = async (hash = '') => { await send('Page.navigate', { url: 'about:blank' }); await send('Page.navigate', { url: BASE + hash }); await sleep(200); await ready(); };
const reload = async () => { await send('Page.reload'); await sleep(200); await ready(); };
const click = async (selector) => { await ev(`document.querySelector(${JSON.stringify(selector)}).click()`); await sleep(250); };
const setSelect = async (id, value) => { await ev(`(() => { const s = document.getElementById('${id}'); s.value = ${JSON.stringify(value)}; s.dispatchEvent(new Event('change')); })()`); await sleep(250); };
const count = () => ev(`document.getElementById('count').textContent`);
const hash = () => ev('location.hash');
const view = () => ev(`document.querySelector('[role=tab][aria-selected=true]').dataset.view + (document.getElementById('panel-tools').hidden ? '' : '+tools') + (document.getElementById('panel-analytics').hidden ? '' : '+analytics')`);
const overflowX = () => ev('document.documentElement.scrollWidth - innerWidth');

try {
  await send('Runtime.enable');
  await send('Page.enable');
  await systemTheme('light');
  await viewport(1400, 1000);
  await open();
  await ev('localStorage.clear()');
  await open();

  // ----- first load -----
  check('opens on the Tools tab', (await view()) === 'tools+tools', await view());
  check(`count shows all ${N} tools`, (await count()) === countText(N), await count());
  check('table shows one row per tool', (await ev(`document.querySelectorAll('.tabulator-row').length`)) === N);
  check('footer shows the count and build date', (await ev(`document.getElementById('built').textContent`)).startsWith(`${N} tools · data built`));
  check('header icon loads', await ev(`(() => { const i = document.querySelector('.brand img'); return i.complete && i.naturalWidth > 0; })()`));
  check('tab icon is set', await ev(`!!document.querySelector('link[rel=icon][href="assets/computer_1.png"]')`));
  check(`flag ⚑ shown on ${expect.review} tools`, (await ev(`document.querySelectorAll('.tabulator-row .flag').length`)) === expect.review);
  check('no horizontal scrolling (1400px)', (await overflowX()) <= 0);
  await shot('01_tools');

  // ----- filters -----
  await ev(`(() => { const q = document.getElementById('q'); q.value = 'clay'; q.dispatchEvent(new Event('input')); })()`);
  await sleep(400);
  check(`search "clay" -> ${expect.clay}`, (await count()) === countText(expect.clay), await count());
  await click('#reset');
  check('Reset clears the search', (await count()) === countText(N) && (await ev(`document.getElementById('q').value`)) === '');
  await setSelect('main', 'CRM');
  check(`main category CRM -> ${expect.crm}`, (await count()) === countText(expect.crm), await count());
  check('filter is written to the hash', (await hash()) === '#main=CRM', await hash());
  await click('#reset');
  await setSelect('freemium', 'Unknown');
  check(`freemium Unknown -> ${expect.freemiumUnknown}`, (await count()) === countText(expect.freemiumUnknown), await count());
  await click('#reset');
  await click('#review');
  check(`"Needs manual review" -> ${expect.review}`, (await count()) === countText(expect.review), await count());
  await click('#reset');
  await open('#tags=AI%20agents');
  check(`tag "AI agents" from the hash -> ${expect.aiAgents}`, (await count()) === countText(expect.aiAgents), await count());
  await open('#main=CRM&freemium=Yes');
  check('hash restores several filters', (await count()) === countText(expect.crmFreemiumYes) && (await ev(`document.getElementById('main').value`)) === 'CRM', await count());
  await open('#view=nope&main=Nope&freemium=Maybe');
  check('invalid hash values are ignored', (await count()) === countText(N) && (await view()) === 'tools+tools', `${await count()} ${await view()}`);
  await open('#q=zzzzqq');
  check('no match: "0 of N" and the empty message', (await count()) === countText(0) && (await ev(`!!document.querySelector('.tabulator-placeholder')`)));

  // ----- completeness -----
  await open();
  check('every row shows five completeness circles', (await ev(`[...document.querySelectorAll('.tabulator-row .score')].every((s) => s.querySelectorAll('.dot').length === 5)`)));
  check('filled circles match the scores', (await ev(`document.querySelectorAll('.tabulator-row .dot.full').length`)) === tools.reduce((n, t) => n + Math.floor(t.score), 0));
  await click('.tabulator-col[tabulator-field=score] .tabulator-col-title');
  check(`sorting by completeness puts the ${expect.fullScore} complete tools first`,
    (await ev(`[...document.querySelectorAll('.tabulator-row .score')].slice(0, ${expect.fullScore}).every((s) => s.querySelectorAll('.dot.full').length === 5)`)));
  await shot('06_completeness_sorted');

  // ----- row details -----
  await open();
  await click('.tabulator-row .tabulator-cell[tabulator-field=main]');
  check('clicking a row opens its details', (await ev(`document.querySelectorAll('.details').length`)) === 1);
  check('details show the chat description row', (await ev(`document.querySelector('.details dt').textContent`)) === 'Said in the chat');
  await click('.tabulator-row .tabulator-cell[tabulator-field=main]');
  check('clicking again closes them', (await ev(`document.querySelectorAll('.details').length`)) === 0);

  // ----- tabs -----
  await setSelect('main', 'CRM');
  await click('#tab-analytics');
  check('Analytics tab opens', (await view()) === 'analytics+analytics', await view());
  check('open tab is kept in the hash', (await hash()).includes('view=analytics'), await hash());
  check('filters apply on the Analytics tab', (await count()) === countText(expect.crm), await count());
  check('main chart has a size after opening', (await ev(`document.getElementById('chart-main').offsetWidth`)) > 300);
  await shot('02_analytics_crm');
  await reload();
  check('reload keeps the tab and filter', (await view()) === 'analytics+analytics' && (await count()) === countText(expect.crm));
  await click('#reset');
  check('Reset keeps the open tab', (await view()) === 'analytics+analytics' && (await count()) === countText(N));
  await ev(`(() => { const ch = Chart.getChart('chart-freemium'); const bar = ch.getDatasetMeta(0).data[0]; const r = ch.canvas.getBoundingClientRect();
    ch.canvas.dispatchEvent(new MouseEvent('click', { clientX: r.left + bar.x - 5, clientY: r.top + bar.y, bubbles: true })); })()`);
  await sleep(300);
  check('clicking a chart bar sets that filter', (await ev(`document.getElementById('freemium').value`)) !== '');
  await click('#reset');
  await ev(`(() => { const t = document.getElementById('tab-analytics'); t.focus(); t.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true })); })()`);
  await sleep(300);
  check('arrow key moves to the next tab', (await view()) === 'tools+tools', await view());

  // ----- theme -----
  await ev('localStorage.clear()');
  await open();
  const theme = () => ev('document.documentElement.dataset.theme');
  check('follows the system: light', (await theme()) === 'light');
  await systemTheme('dark'); await sleep(300);
  check('follows the system: switches to dark', (await theme()) === 'dark');
  await systemTheme('light'); await sleep(300);
  await click('#theme-button');
  check('button switches to dark and saves it', (await theme()) === 'dark' && (await ev(`localStorage.getItem('theme')`)) === 'dark');
  await reload();
  check('saved theme wins over the system after reload', (await theme()) === 'dark');
  await shot('03_dark');
  await ev(`localStorage.setItem('theme', 'junk')`);
  await reload();
  check('a broken saved theme falls back to the system', (await theme()) === 'light');

  // ----- text size -----
  await ev('localStorage.clear()');
  await open();
  const rootPx = () => ev(`parseFloat(getComputedStyle(document.documentElement).fontSize)`);
  check('text size starts at M', (await ev('document.documentElement.dataset.size')) === 'M');
  const mPx = await rootPx();
  await click('[data-set-size=L]');
  const lPx = await rootPx();
  check('L makes the text bigger and is saved', lPx > mPx && (await ev(`localStorage.getItem('size')`)) === 'L', `${mPx} -> ${lPx}`);
  await reload();
  check('saved text size is kept after reload', (await ev('document.documentElement.dataset.size')) === 'L');
  await click('[data-set-size=S]');
  check('S makes the text smaller', (await rootPx()) < mPx);
  await ev(`localStorage.setItem('size', 'XXL')`);
  await reload();
  check('a broken saved size falls back to M', (await ev('document.documentElement.dataset.size')) === 'M');

  // ----- narrow screens -----
  for (const size of ['S', 'M', 'L']) {
    for (const width of [390, 1000]) {
      await viewport(width, 844);
      await ev(`localStorage.setItem('size', '${size}')`);
      await open();
      const toolsOverflow = await overflowX();
      await click('#tab-analytics');
      const chartsOverflow = await overflowX();
      check(`no horizontal scrolling at ${width}px, size ${size}`, toolsOverflow <= 0 && chartsOverflow <= 0, `tools ${toolsOverflow}px, analytics ${chartsOverflow}px`);
      if (width === 390 && size === 'M') { await shot('05_phone_analytics'); await click('#tab-tools'); await shot('04_phone_tools'); }
    }
  }
  await ev('localStorage.clear()');

  check('no errors in the browser console', pageErrors.length === 0, pageErrors.join(' | '));
} catch (err) {
  check('test run finished', false, err.message);
} finally {
  ws.close();
  chrome.kill();
  server.close();
  await sleep(300);
  rmSync(profile, { recursive: true, force: true });
}

const failed = results.filter((ok) => !ok).length;
console.log(`\n${results.length - failed} passed, ${failed} failed. Screenshots: ${shots}`);
process.exit(failed ? 1 : 0);
