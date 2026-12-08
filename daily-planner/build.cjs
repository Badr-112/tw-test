// Builds the daily planner: inlines icons, then renders PDF (A4) + PNG (300 DPI).
// Usage: node build.cjs
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = __dirname;
const OUT = path.join(ROOT, 'output');
fs.mkdirSync(OUT, { recursive: true });

function icon(name) {
  const svg = fs.readFileSync(path.join(ROOT, 'icons', `${name}.svg`), 'utf8');
  return svg
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<svg[^>]*>/, m => m.replace(/\s(class|width|height)="[^"]*"/g, ''))
    .replace(/\s*\n\s*/g, ' ')
    .trim();
}

let html = fs.readFileSync(path.join(ROOT, 'src', 'planner.html'), 'utf8');
html = html.replace(/\{\{icon:([a-z0-9-]+)\}\}/g, (_, n) => icon(n));
html = html.replace('href="planner.css"', 'href="../src/planner.css"');
const htmlPath = path.join(OUT, 'planner.html');
fs.writeFileSync(htmlPath, html);

(async () => {
  const browser = await chromium.launch();
  // 210mm @ 96 css-px/in = 793.7px. Scale 3.125 → 2480 × 3508 px = A4 @ 300 DPI.
  const page = await browser.newPage({
    viewport: { width: 794, height: 1123 },
    deviceScaleFactor: 3.125,
  });
  await page.emulateMedia({ media: 'print' });
  await page.goto('file://' + htmlPath);
  await page.evaluate(() => document.fonts.ready);

  // Layout QA: page must not overflow, no element may leave the sheet.
  const qa = await page.evaluate(() => {
    const pg = document.querySelector('.page');
    const r = pg.getBoundingClientRect();
    const out = [];
    for (const el of pg.querySelectorAll('*')) {
      const b = el.getBoundingClientRect();
      if (b.width === 0) continue;
      if (b.right > r.right + 0.5 || b.left < r.left - 0.5 || b.bottom > r.bottom + 0.5)
        out.push(el.className || el.tagName);
    }
    const over = [];
    for (const el of pg.querySelectorAll('.card, .goal, .masthead')) {
      if (el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1)
        over.push(el.className);
    }
    const fonts = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight);
    return { pageH: pg.scrollHeight, clientH: pg.clientHeight, outside: out, overflow: over, fonts, boxes: document.querySelectorAll('.box').length };
  });
  console.log(JSON.stringify(qa, null, 1));

  await page.screenshot({ path: path.join(OUT, 'daily-planner-preview.png'), fullPage: false, clip: { x: 0, y: 0, width: 793.7, height: 1122.5 } });
  await page.pdf({
    path: path.join(OUT, 'daily-planner-A4.pdf'),
    preferCSSPageSize: true,
    printBackground: true,
    margin: { top: 0, right: 0, bottom: 0, left: 0 },
  });
  await browser.close();
  console.log('done →', OUT);
})();
