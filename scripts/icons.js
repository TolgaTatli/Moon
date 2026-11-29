// Renders og-hub.png (1200x630) and the PNG icons. Runs inside the Playwright Docker image only (see scripts/render.sh).
const { chromium } = require('playwright-core'); const fs = require('fs');
(async () => {
  const exe = '/ms-playwright/' + fs.readdirSync('/ms-playwright').find(d => d.startsWith('chromium-')) + '/chrome-linux/chrome';
  const b = await chromium.launch({ executablePath: exe, args: ['--no-sandbox'] });
  const root = '/site/';
  let p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.goto('file://' + root + 'scripts/og-hub.html'); await p.screenshot({ path: root + 'og-hub.png' }); await p.close();
  const svg = fs.readFileSync(root + 'favicon.svg', 'utf8');
  for (const [n, px] of [['favicon-32.png', 32], ['apple-touch-icon.png', 180]]) {
    p = await b.newPage({ viewport: { width: px, height: px } });
    await p.setContent(`<html><body style="margin:0;background:#1d4e89">${svg.replace('<svg ', `<svg width="${px}" height="${px}" style="display:block" `)}</body></html>`);
    await p.screenshot({ path: root + n }); await p.close();
  }
  await b.close();
})();
