const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
(async () => {
  const mode = process.argv[2] || 'stills'; const pageName = process.env.PAGE || 'index.html';
  const out = path.join(__dirname, (process.env.OUT||'') + (mode === 'stills' ? 'stills' : 'frames'));
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => console.log('console:', m.text()));
  page.on('pageerror', e => console.log('pageerror:', e.message));
  await page.goto('http://127.0.0.1:8765/' + pageName);
  await page.waitForFunction(() => window.ready === true, null, { timeout: 120000 });
  const fps = 30, dur = await page.evaluate(() => window.DUR || 15);
  const times = mode === 'stills' ? (process.argv[3] || '1.5,4.3,7.6,10.8,12.4,13.9').split(',').map(Number)
    : Array.from({ length: fps * dur }, (_, i) => i / fps);
  const t0 = Date.now();
  for (let i = 0; i < times.length; i++) {
    const t = times[i]; if (process.env.FROM && (t < +process.env.FROM || t >= +process.env.TO)) continue;
    await page.evaluate(t => window.renderAt(t), t);
    const name = mode === 'stills' ? `s_${t.toFixed(2)}.jpg` : `f_${String(i).padStart(5, '0')}.jpg`;
    await page.screenshot({ path: path.join(out, name), type: 'jpeg', quality: 94 });
    if (i % 30 === 0) console.log(`frame ${i}/${times.length} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  await browser.close();
})();
