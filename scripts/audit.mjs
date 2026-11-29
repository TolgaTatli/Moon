// Docker-only audit, run through scripts/audit.sh: node audit.mjs <outdir> <mode: live|local> <slug...>   (slug "_hub" = root page, "_404" = /404.html).
// Lighthouse mobile, LH_RUNS runs per page (default 3, medians reported), axe at 375 and 1280 in both languages, horizontal-scroll check at 4 widths.
import https from 'node:https'; import zlib from 'node:zlib'; import fs from 'node:fs'; import path from 'node:path';
import { createRequire } from 'node:module'; const require = createRequire(import.meta.url);
const { chromium } = require('playwright-core'); const axeSrc = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const lighthouse = (await import('lighthouse')).default; const chromeLauncher = require('chrome-launcher');
const [out, mode, ...slugs] = process.argv.slice(2); const SEO = '/sites'; const HUB = process.env.HUB_DIR || 'brianallengit.github.io'; const HOST = 'brianallengit.github.io';
const CHROME = fs.readdirSync('/ms-playwright').filter(d => d.startsWith('chromium-'))[0]; const exe = `/ms-playwright/${CHROME}/chrome-linux/chrome`;
const types = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', png: 'image/png', svg: 'image/svg+xml', xml: 'application/xml', txt: 'text/plain; charset=utf-8', webmanifest: 'application/manifest+json', json: 'application/json', jpg: 'image/jpeg', gif: 'image/gif' };
let server;
if (mode === 'local') {
  server = https.createServer({ key: fs.readFileSync('/tmp/k.pem'), cert: fs.readFileSync('/tmp/c.pem') }, (req, res) => {
    const u = new URL(req.url, 'http://x'); let p = decodeURIComponent(u.pathname); const seg = p.split('/')[1];
    let dir = SEO + '/' + HUB, rel = p;
    if (seg && fs.existsSync(`${SEO}/${seg}/index.html`) && seg !== HUB) { dir = `${SEO}/${seg}`; rel = p.slice(seg.length + 1); }
    if (rel.endsWith('/')) rel += 'index.html';
    const f = path.join(dir, rel);
    if (!f.startsWith(dir) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end('nf'); }
    const ext = f.split('.').pop(); const hd = { 'content-type': types[ext] || 'application/octet-stream' }; if (process.env.GZIP && /html|css|js|svg|xml|txt/.test(ext) && /gzip/.test(req.headers['accept-encoding'] || '')) { hd['content-encoding'] = 'gzip'; res.writeHead(200, hd); fs.createReadStream(f).pipe(zlib.createGzip()).pipe(res); } else { res.writeHead(200, hd); fs.createReadStream(f).pipe(res); }
  }).listen(8443);
}
const flags = ['--no-sandbox', '--headless=new', '--disable-gpu'].concat(mode === 'local' ? [`--host-resolver-rules=MAP ${HOST} 127.0.0.1:8443`, '--ignore-certificate-errors'] : []);
const base = `https://${HOST}`;
fs.mkdirSync(out, { recursive: true }); const summary = {};
for (const slug of slugs) {
  const url = slug === '_hub' ? `${base}/` : slug === '_404' ? `${base}/404.html` : `${base}/${slug}/`; const r = { url };
  // Lighthouse (mobile defaults)
  const RUNS = +(process.env.LH_RUNS || 3); const runs = []; let lastLhr;
  for (let i = 0; i < RUNS; i++) {
    const chrome = await chromeLauncher.launch({ chromePath: exe, chromeFlags: flags });
    const lh = await lighthouse(url, { port: chrome.port, output: 'json', logLevel: 'error', onlyCategories: ['performance', 'accessibility', 'best-practices', 'seo'] });
    await chrome.kill(); lastLhr = lh.lhr; runs.push(Object.fromEntries(Object.entries(lh.lhr.categories).map(([k, v]) => [k, Math.round(v.score * 100)])));
  }
  const med = a => { const x = [...a].sort((p, q) => p - q); return x[Math.floor(x.length / 2)]; };
  r.lhRuns = runs; r.lighthouse = Object.fromEntries(Object.keys(runs[0]).map(k => [k, med(runs.map(x => x[k]))]));
  const c = lastLhr.categories; const lh = { lhr: lastLhr };
  r.seoFailed = Object.values(lh.lhr.audits).filter(a => c.seo.auditRefs.some(x => x.id === a.id) && a.score !== null && a.score < 1).map(a => a.id);
  fs.writeFileSync(`${out}/${slug}.lighthouse.json`, JSON.stringify(lh.lhr.categories) );
  // axe + overflow + screenshots
  const browser = await chromium.launch({ executablePath: exe, args: flags }); r.axe = {}; r.overflow = {};
  for (const lang of ['es', 'en']) for (const w of [320, 375, 768, 1280]) {
    const ctx = await browser.newContext({ ignoreHTTPSErrors: true, viewport: { width: w, height: w < 700 ? 812 : 900 }, deviceScaleFactor: 1, bypassCSP: true }); const pg = await ctx.newPage();
    await pg.goto(slug === '_hub' && lang === 'en' ? url + 'en/' : url + (lang === 'en' ? '?lang=en' : ''), { waitUntil: 'load' });
    if (lang === 'en' && !(await pg.evaluate(() => document.documentElement.lang)).startsWith('en')) { const b = await pg.$('#lang-en, [data-lang=en]'); if (b) await b.click(); }
    if (lang === 'es' && (await pg.evaluate(() => document.documentElement.lang)) !== 'es') { const b = await pg.$('#lang-es'); if (b) await b.click(); }
    await pg.waitForTimeout(150);
    if (w === 375 || w === 1280) { await pg.addScriptTag({ content: axeSrc }); const a = await pg.evaluate(() => axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] })); r.axe[`${lang}-${w}`] = a.violations.map(v => `${v.id}(${v.nodes.length})`); }
    r.overflow[`${lang}-${w}`] = await pg.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    if (lang === 'es' || slug === '_hub') await pg.screenshot({ path: `${out}/${slug}-${lang}-${w}.png`, fullPage: false });
    await ctx.close();
  }
  await browser.close(); summary[slug] = r; console.log(JSON.stringify({ slug, ...r }));
}
fs.writeFileSync(`${out}/summary.json`, JSON.stringify(summary, null, 1)); if (server) server.close(); process.exit(0);
