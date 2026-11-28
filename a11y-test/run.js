const puppeteer = require('puppeteer-core');
const fs = require('fs');
const axeSrc = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const BASE = process.env.BASE || 'http://127.0.0.1:8765/';
const pages = process.env.PAGES !== undefined ? process.env.PAGES.split(',') : ['', 'physiotherapie/', 'ergotherapie/', 'handtherapie/', 'therapiehof/', 'hausbesuch/', 'kurse/', 'ihr-besuch/', 'praxis-team/', 'anfahrt/', 'termin/', 'karriere/', 'kontakt/', 'leichte-sprache/', 'barrierefreiheit/', 'impressum/', 'datenschutz/', 'sitemap/'];
(async () => {
  const browser = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox', '--headless=new'] });
  let total = 0; const report = [];
  const host = new URL(BASE).host;
  for (const w of [375, 1280]) {
    for (const p of pages) {
      const page = await browser.newPage();
      await page.setViewport({ width: w, height: 900 }); if (w === 1280) await page.setBypassCSP(true);
      const ext = []; const consoleErr = [];
      page.on('request', r => { const u = new URL(r.url()); if (u.host !== host && !u.protocol.startsWith('data')) ext.push(r.url()); });
      page.on('console', m => { if (m.type() === 'error') consoleErr.push(m.text()); });
      const resp = await page.goto(BASE + p, { waitUntil: 'networkidle0' });
      await page.evaluate(axeSrc);
      const res = await page.evaluate(async () => await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] } }));
      const cookies = await page.cookies();
      const ls = await page.evaluate(() => localStorage.length + sessionStorage.length);
      const scroll = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
      total += res.violations.length;
      report.push({ w, p, status: resp.status(), violations: res.violations.map(v => ({ id: v.id, impact: v.impact, n: v.nodes.length, t: v.nodes.slice(0, 2).map(n => n.target.join(' ')) })), incomplete: res.incomplete.map(v => v.id), ext, cookies: cookies.length, storage: ls, hscroll: scroll, consoleErr });
      await page.close();
    }
  }
  // Formular-Test
  const page = await browser.newPage();
  await page.setViewport({ width: 375, height: 900 });
  await page.goto(BASE + 'termin/', { waitUntil: 'networkidle0' });
  await page.click('button[type=submit]');
  const f1 = await page.evaluate(() => ({ active: document.activeElement.id, box: document.getElementById('fehler').innerText, invalid: document.querySelectorAll('[aria-invalid=true]').length }));
  await page.evaluate(axeSrc);
  const fa = await page.evaluate(async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] } })).violations.map(v => v.id));
  await page.type('#name', 'Erika Test'); await page.type('#tel', '01234 5678'); await page.click('#st3'); await page.click('#ds');
  await page.click('button[type=submit]');
  const f2 = await page.evaluate(() => ({ active: document.activeElement.id, status: document.getElementById('status').innerText }));
  // Tastatur: erste Tab-Stops
  await page.goto(BASE, { waitUntil: 'networkidle0' });
  const tabs = [];
  for (let i = 0; i < 6; i++) { await page.keyboard.press('Tab'); tabs.push(await page.evaluate(() => (document.activeElement.innerText || document.activeElement.id || document.activeElement.tagName).trim().slice(0, 40))); }
  // Menü mobil
  const menu = await page.evaluate(() => { const b = document.querySelector('.menu-toggle'); return { hidden: b.hidden, exp: b.getAttribute('aria-expanded'), navVisible: getComputedStyle(document.getElementById('hauptmenue')).display }; });
  await page.focus('.menu-toggle'); await page.keyboard.press('Enter');
  const menu2 = await page.evaluate(() => ({ exp: document.querySelector('.menu-toggle').getAttribute('aria-expanded'), navVisible: getComputedStyle(document.getElementById('hauptmenue')).display }));
  await browser.close();
  fs.writeFileSync(process.env.REPORT || 'axe-report.json', JSON.stringify({ total, report, form: { f1, fa, f2 }, tabs, menu, menu2 }, null, 1));
  console.log('AXE violations total:', total);
  for (const r of report) if (r.violations.length || r.ext.length || r.cookies || r.storage || r.hscroll || r.consoleErr.length || r.status !== 200) console.log(JSON.stringify(r));
  const probleme = report.filter(r => r.violations.length || r.ext.length || r.cookies || r.storage || r.hscroll || r.consoleErr.length || r.status >= 400).length + fa.length;
  if (total || probleme) { console.error('FEHLER: Barrierefreiheit/Regeln verletzt, Veröffentlichung gestoppt.'); process.exitCode = 1; }
  console.log('form', JSON.stringify({ f1, fa, f2 })); console.log('tabs', tabs); console.log('menu', menu, menu2);
})();
