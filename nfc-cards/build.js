// Builds the three جوال الذكي NFC table cards: print PDF (front + back, with bleed),
// PNG previews, and an installation / programming guide.
// Usage: node build.js            (reads config.json)
const fs = require('fs');
const path = require('path');
const QRCode = require('qrcode');
const icons = require('simple-icons');
const { chromium } = require('playwright');

const ROOT = __dirname;
const cfg = JSON.parse(fs.readFileSync(process.env.CONFIG || path.join(ROOT, 'config.json'), 'utf8'));
const OUT = process.env.OUT || path.join(ROOT, 'output');
fs.mkdirSync(path.join(OUT, 'pdf'), { recursive: true });
fs.mkdirSync(path.join(OUT, 'png'), { recursive: true });

const { widthMm: W, heightMm: H, bleedMm: B } = cfg.size;
const Z = cfg.nfcZone;
const C = cfg.brand;

// ---------- assets ----------
const b64 = (p) => fs.readFileSync(p).toString('base64');
const fontFace = [400, 500, 700, 800].map((w) => `
@font-face{font-family:'Tajawal';font-weight:${w};unicode-range:U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F;
  src:url(data:font/woff2;base64,${b64(path.join(ROOT, `fonts/tajawal-arabic-${w}-normal.woff2`))}) format('woff2');}
@font-face{font-family:'Tajawal';font-weight:${w};unicode-range:U+0000-00FF,U+2000-206F,U+20AC,U+2122;
  src:url(data:font/woff2;base64,${b64(path.join(ROOT, `fonts/tajawal-latin-${w}-normal.woff2`))}) format('woff2');}`).join('');

const logoPath = C.logo && path.join(ROOT, C.logo);
const hasLogo = logoPath && fs.existsSync(logoPath);
const logoSrc = hasLogo ? `data:image/${path.extname(logoPath).slice(1).replace('jpg', 'jpeg')};base64,${b64(logoPath)}` : null;

function platformBadge(card, sizeMm) {
  const ic = icons[card.icon];
  // Official brand colours: WhatsApp green glyph-on-white, Snapchat ghost on yellow, Maps pin in blue.
  const styles = {
    siWhatsapp: { bg: '#25D366', fg: '#FFFFFF', stroke: 'none' },
    siSnapchat: { bg: '#FFFC00', fg: '#FFFFFF', stroke: '#000000' },
    siGooglemaps: { bg: '#FFFFFF', fg: '#4285F4', stroke: 'none' },
  }[card.icon];
  return `<svg class="badge" viewBox="0 0 24 24" style="width:${sizeMm}mm;height:${sizeMm}mm">
    <rect x="0" y="0" width="24" height="24" rx="6" fill="${styles.bg}"/>
    <g transform="translate(4.2 4.2) scale(0.65)"><path d="${ic.path}" fill="${styles.fg}" stroke="${styles.stroke}" stroke-width="${styles.stroke === 'none' ? 0 : 1.1}" stroke-linejoin="round" paint-order="stroke"/></g></svg>`;
}

const titleIcons = {
  star: `<svg viewBox="0 0 24 24"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6-4.9-4.6 6.6-.8z" fill="#FFC83D"/></svg>`,
  chat: `<svg viewBox="0 0 24 24"><path d="M4 4h16a2 2 0 012 2v10a2 2 0 01-2 2H9l-5 4v-4a2 2 0 01-2-2V6a2 2 0 012-2z" fill="#fff"/><circle cx="8" cy="11" r="1.4" fill="${C.purple}"/><circle cx="12" cy="11" r="1.4" fill="${C.purple}"/><circle cx="16" cy="11" r="1.4" fill="${C.purple}"/></svg>`,
  ghost: `<svg viewBox="0 0 24 24"><path d="${icons.siSnapchat.path}" fill="#fff"/></svg>`,
};

// Phone approaching the NFC target, with contactless waves. Units = mm, origin = trim top-left.
function hero(card) {
  const cx = Z.centerXmm, cy = Z.centerYmm, r = Z.diameterMm / 2;
  const ic = icons[card.icon];
  const waves = [0, 1, 2].map((i) => {
    const rr = r + 3.4 + i * 3.6;
    return `<circle cx="${cx}" cy="${cy}" r="${rr}" fill="none" stroke="#fff" stroke-opacity="${0.32 - i * 0.09}" stroke-width="0.6"/>`;
  }).join('');
  // contactless glyph (generic, not the NFC Forum N-Mark)
  const cl = [0, 1, 2, 3].map((i) => {
    const rad = 2.2 + i * 2.3, a = 0.78, ox = cx - 4.5, oy = cy - 2.5;
    const x1 = ox + rad * Math.cos(-a), y1 = oy + rad * Math.sin(-a);
    const x2 = ox + rad * Math.cos(a), y2 = oy + rad * Math.sin(a);
    return `<path d="M${x1} ${y1} A${rad} ${rad} 0 0 1 ${x2} ${y2}" fill="none" stroke="${C.purple}" stroke-width="1.3" stroke-linecap="round"/>`;
  }).join('');
  return `<svg class="hero" viewBox="0 0 ${W} ${H}" style="position:absolute;left:${B}mm;top:${B}mm;width:${W}mm;height:${H}mm">
    <defs>
      <linearGradient id="scr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7B4BB0"/><stop offset="1" stop-color="${C.purpleDark}"/></linearGradient>
      <filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="1.2" stdDeviation="1.4" flood-color="#160826" flood-opacity="0.45"/></filter>
    </defs>
    ${waves}
    <circle cx="${cx}" cy="${cy}" r="${r}" fill="#fff" filter="url(#sh)"/>
    <circle cx="${cx}" cy="${cy}" r="${r - 2.2}" fill="none" stroke="${C.purple}" stroke-opacity="0.18" stroke-width="0.5" stroke-dasharray="1.2 1.2"/>
    ${cl}
    <circle cx="${cx - 4.5}" cy="${cy - 2.5}" r="1.1" fill="${C.purple}"/>
    <text x="${cx}" y="${cy + 9.2}" text-anchor="middle" font-family="Tajawal" font-weight="800" font-size="3.6" letter-spacing="0.3" fill="${C.purple}">NFC</text>
    <!-- motion arcs between phone and target -->
    <path d="M${cx + 12} ${cy - 13} q 3.5 2.5 3 7" fill="none" stroke="#fff" stroke-width="0.8" stroke-linecap="round" stroke-opacity="0.9"/>
    <path d="M${cx + 16} ${cy - 15.5} q 5 4 4 10" fill="none" stroke="#fff" stroke-width="0.8" stroke-linecap="round" stroke-opacity="0.55"/>
    <!-- phone -->
    <g transform="translate(${cx + 25} ${cy - 13}) rotate(-22) scale(0.82)" filter="url(#sh)">
      <rect x="-10" y="-17.5" width="20" height="35" rx="3.6" fill="#fff"/>
      <rect x="-8.6" y="-15.2" width="17.2" height="30.4" rx="2.4" fill="url(#scr)"/>
      <rect x="-2.6" y="-16.6" width="5.2" height="0.9" rx="0.45" fill="${C.purpleDark}" opacity="0.5"/>
      <g transform="translate(-4.5 -7) scale(0.375)"><path d="${ic.path}" fill="#fff"/></g>
      <rect x="-5.5" y="5" width="11" height="1.3" rx="0.65" fill="#fff" opacity="0.85"/>
      <rect x="-3.8" y="7.6" width="7.6" height="1.1" rx="0.55" fill="#fff" opacity="0.45"/>
    </g>
  </svg>`;
}

const logoBlock = (cls) => hasLogo
  ? `<img class="${cls}" src="${logoSrc}" alt="${C.nameAr}">`
  : `<div class="${cls} logo-ph"><span>ضع شعار ${C.nameAr} هنا</span><small>assets/logo.png</small></div>`;

async function qrBlock(card) {
  if (!card.url) return `<div class="qr qr-ph"><span>QR</span><small>بانتظار الرابط</small></div>`;
  const svg = await QRCode.toString(card.url, { type: 'svg', errorCorrectionLevel: 'M', margin: 0, color: { dark: C.purpleDark, light: '#0000' } });
  return `<div class="qr">${svg}</div>`;
}

const css = () => `${fontFace}
@page{size:${W + 2 * B}mm ${H + 2 * B}mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{font-family:'Tajawal',sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{position:relative;width:${W + 2 * B}mm;height:${H + 2 * B}mm;overflow:hidden;page-break-after:always;color:#fff;
  background:radial-gradient(120% 70% at 50% 42%, #6E3AA3 0%, ${C.purple} 45%, ${C.purpleDark} 100%)}
.trim{position:absolute;left:${B}mm;top:${B}mm;width:${W}mm;height:${H}mm}
.deco{position:absolute;border-radius:50%;border:0.35mm solid rgba(255,255,255,.07)}
.head{position:absolute;top:7mm;left:0;right:0;display:flex;justify-content:center}
.logo{height:17mm;max-width:62mm;object-fit:contain;background:#fff;border-radius:4mm;padding:2mm 4mm}
.logo-ph{width:52mm;height:17mm;border:0.4mm dashed rgba(255,255,255,.8);border-radius:4mm;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:700;font-size:3.4mm;background:rgba(255,255,255,.06)}
.logo-ph small{font-weight:400;font-size:2.4mm;opacity:.7;direction:ltr}
.title{position:absolute;top:28mm;left:6mm;right:6mm;text-align:center;direction:rtl}
.title h1{font-weight:800;font-size:7mm;line-height:1.15;display:flex;align-items:center;justify-content:center;gap:1.8mm}
.title h1 svg{width:6.2mm;height:6.2mm;flex:none}
.title p{margin-top:1.4mm;font-weight:500;font-size:3.7mm;opacity:.88}
.cta{position:absolute;top:${Z.centerYmm + Z.diameterMm / 2 + 6.5}mm;left:5mm;right:5mm;text-align:center;direction:rtl}
.cta .c1{display:block;font-weight:800;font-size:11.5mm;line-height:1;letter-spacing:-.1mm}
.cta .c2{display:inline-block;margin-top:0.8mm;font-weight:800;font-size:5.2mm;line-height:1;color:${C.purple};background:#fff;border-radius:10mm;padding:1.6mm 6mm 1.1mm}
.panel{position:absolute;left:6mm;right:6mm;bottom:5mm;height:26mm;background:#fff;border-radius:4.5mm;color:${C.purpleDark};
  display:flex;flex-direction:row-reverse;align-items:center;padding:2.2mm;gap:3mm;box-shadow:0 1mm 3mm rgba(20,6,40,.35)}
.qr{width:22mm;height:22mm;flex:none}
.qr svg{width:100%;height:100%;display:block}
.qr-ph{border:0.4mm dashed ${C.purple};border-radius:2mm;display:flex;flex-direction:column;align-items:center;justify-content:center;color:${C.purple};font-weight:800;font-size:5mm}
.qr-ph small{font-size:2.4mm;font-weight:500}
.ptext{flex:1;direction:rtl;text-align:right}
.prow{display:flex;align-items:center;gap:2mm;direction:rtl}
.prow b{font-weight:800;font-size:4mm;direction:ltr}
.badge{flex:none;box-shadow:0 0 0 0.25mm rgba(0,0,0,.08);border-radius:1.6mm}
.ptext .hint{margin-top:1.2mm;font-weight:700;font-size:2.9mm;line-height:1.35}
.ptext .scan{margin-top:1mm;font-weight:500;font-size:2.6mm;opacity:.72}
/* back */
.back .center{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6mm;direction:rtl;text-align:center}
.back .logo{height:24mm;max-width:72mm}
.back .logo-ph{width:66mm;height:24mm}
.back h2{font-weight:800;font-size:9mm}
.back .line{width:18mm;height:0.6mm;background:rgba(255,255,255,.5);border-radius:1mm}
.back p{font-weight:500;font-size:4mm;opacity:.85}
.back .foot{position:absolute;bottom:9mm;left:0;right:0;display:flex;justify-content:center;gap:3mm}
`;

const decos = () => `
  <div class="deco" style="width:90mm;height:90mm;left:-38mm;top:-30mm"></div>
  <div class="deco" style="width:70mm;height:70mm;right:-34mm;top:40mm"></div>
  <div class="deco" style="width:120mm;height:120mm;left:-50mm;bottom:-80mm"></div>`;

async function frontHTML(card) {
  return `<section class="page front">${decos()}
  ${hero(card)}
  <div class="trim">
    <div class="head">${logoBlock('logo')}</div>
    <div class="title"><h1><span>${card.title}</span>${titleIcons[card.titleIcon]}</h1><p>${card.subtitle}</p></div>
    <div class="cta"><span class="c1">${card.cta1}</span><span class="c2">${card.cta2}</span></div>
    <div class="panel">
      ${await qrBlock(card)}
      <div class="ptext">
        <div class="prow">${platformBadge(card, 7)}<b>${card.platform}</b></div>
        <div class="hint">${card.hint}</div>
        <div class="scan">جوالك لا يدعم NFC؟ امسح الرمز بالكاميرا</div>
      </div>
    </div>
  </div></section>`;
}

function backHTML(card) {
  return `<section class="page back">${decos()}
  <div class="trim"><div class="center">
    ${logoBlock('logo')}
    <div class="line"></div>
    <h2>${C.nameAr}</h2>
    <p>شكراً لزيارتكم</p>
  </div>
  <div class="foot">${cfg.cards.map((c) => platformBadge(c, 7)).join('')}</div>
  </div></section>`;
}

const doc = (body) => `<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>${css()}</style></head><body>${body}</body></html>`;

// ---------- installation / programming guide ----------
function guideHTML() {
  const rows = cfg.cards.map((c) => `<tr><td>${c.platform}</td>${c.url ? `<td class="ltr">${c.url}</td>` : '<td><b style="color:#c0392b">بانتظار الرابط من العميل</b></td>'}<td>${c.urlNote}</td></tr>`).join('');
  const x = Z.centerXmm, y = Z.centerYmm, d = Z.diameterMm;
  return `<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>${fontFace}
  @page{size:A4;margin:14mm}
  body{font-family:'Tajawal';color:#222;font-size:10.5pt;line-height:1.6}
  h1{color:${C.purple};font-size:18pt;margin:0 0 2mm} h2{color:${C.purple};font-size:13pt;margin:6mm 0 2mm}
  .ltr{direction:ltr;text-align:left;font-family:monospace;font-size:9pt}
  table{border-collapse:collapse;width:100%} td,th{border:1px solid #ddd;padding:2mm;vertical-align:top} th{background:#f3eefa}
  .wrap{display:flex;gap:8mm;align-items:flex-start} .note{background:#f7f3fc;border-right:3px solid ${C.purple};padding:3mm}
  ol li,ul li{margin-bottom:1mm}</style></head><body>
  <h1>دليل تركيب وبرمجة شرائح NFC — ${C.nameAr}</h1>
  <div class="note"><b>مهم:</b> الطباعة وبرمجة الشريحة خطوتان مستقلتان. التصميم يُطبع من ملف PDF، والشريحة تُبرمج بالرابط بعد الطباعة بتطبيق على الجوال. الرابط داخل الشريحة يمكن تعديله لاحقاً ما لم تُقفل الشريحة.</div>
  <h2>١) مكان تركيب الشريحة</h2>
  <div class="wrap">
    <svg viewBox="-12 -8 128 170" style="width:62mm;flex:none;direction:ltr">
      <rect x="0" y="0" width="${W}" height="${H}" rx="2" fill="${C.purple}"/>
      <rect x="-${B}" y="-${B}" width="${W + 2 * B}" height="${H + 2 * B}" fill="none" stroke="#bbb" stroke-dasharray="2 1.5" stroke-width="0.4"/>
      <circle cx="${x}" cy="${y}" r="${d / 2}" fill="#fff"/>
      <circle cx="${x}" cy="${y}" r="12.5" fill="none" stroke="#e5484d" stroke-width="0.9" stroke-dasharray="2 1"/>
      <line x1="0" y1="${y}" x2="${x - 12.5}" y2="${y}" stroke="#e5484d" stroke-width="0.4"/>
      <line x1="${x}" y1="0" x2="${x}" y2="${y - 12.5}" stroke="#e5484d" stroke-width="0.4"/>
      <text x="${x / 2}" y="${y - 1.5}" font-size="4" text-anchor="middle" fill="#fff">${x} mm</text>
      <text x="${x + 2}" y="${y / 2}" font-size="4" fill="#fff">${y} mm</text>
      <text x="${W / 2}" y="${H + 9}" font-size="4.5" text-anchor="middle" fill="#555">${W} × ${H} mm (+${B} mm نزف)</text>
    </svg>
    <div>
      <ul>
        <li>تُلصق الشريحة على <b>ظهر</b> البطاقة الأمامية، خلف دائرة «NFC» البيضاء مباشرة.</li>
        <li>مركز الشريحة: <b>${x} مم</b> من الحافة اليسرى، و<b>${y} مم</b> من الحافة العلوية (بعد القص).</li>
        <li>الدائرة المطبوعة قطرها ${d} مم؛ مناسبة لملصق دائري ‎25–30‎ مم (الخط الأحمر = ملصق 25 مم).</li>
        <li>الشريحة المقترحة: <b>NTAG215</b> أو NTAG213 (متوافقة مع آيفون وأندرويد).</li>
        <li>لا تُستخدم أحبار معدنية أو رقائق ذهبية/فضية (Foil) في منطقة الدائرة ولا خلفها.</li>
        <li>لا يُثبت الكرت على قاعدة أو سطح معدني؛ إذا لزم ذلك استخدم شريحة <b>Anti‑Metal</b> (بطبقة فيرايت).</li>
        <li>سماكة الأكريليك أو PVC أمام الشريحة يفضل ألا تتجاوز 3 مم ليبقى مدى القراءة جيداً.</li>
      </ul>
    </div>
  </div>
  <h2>٢) رابط كل شريحة</h2>
  <table><tr><th>البطاقة</th><th>الرابط المبرمج في الشريحة وفي QR</th><th>ملاحظة</th></tr>${rows}</table>
  <h2>٣) طريقة البرمجة (لكل شريحة)</h2>
  <ol>
    <li>ثبّت تطبيق <b>NFC Tools</b> (آيفون وأندرويد) — مجاني.</li>
    <li>Write ← Add a record ← <b>URL / URI</b> ← الصق الرابط الخاص بالبطاقة من الجدول أعلاه.</li>
    <li>اضغط Write ثم قرّب الجوال من الشريحة حتى تظهر رسالة النجاح.</li>
    <li>اختبر: أغلق التطبيق، قرّب الآيفون (الجزء العلوي الخلفي) ثم الأندرويد (منتصف الظهر) من الدائرة؛ يجب أن يُفتح الرابط الصحيح.</li>
    <li>بعد التأكد فقط: Other ← <b>Lock tag</b> لمنع العبث (القفل نهائي ولا يمكن التراجع عنه).</li>
    <li>ضع ملصقاً صغيراً على ظهر كل شريحة باسم البطاقة لتجنب الخلط بين الشرائح الثلاث.</li>
  </ol>
  <h2>٤) قائمة الاختبار</h2>
  <ul>
    <li>QR: امسح كل رمز بكاميرا iPhone وكاميرا Android (أو Google Lens) وتأكد من الوجهة.</li>
    <li>Google Maps: يجب أن يفتح نافذة كتابة التقييم مباشرة (رابط ‎g.page/r/…/review‎).</li>
    <li>WhatsApp: يفتح محادثة مع رقم ${C.nameAr} الصحيح.</li>
    <li>Snapchat: يفتح صفحة الحساب مع زر «إضافة».</li>
  </ul>
  </body></html>`;
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 3 });
  const pxW = Math.round((W + 2 * B) / 25.4 * 96), pxH = Math.round((H + 2 * B) / 25.4 * 96);
  await page.setViewportSize({ width: pxW, height: pxH });
  for (const card of cfg.cards) {
    const front = await frontHTML(card), back = backHTML(card);
    await page.setContent(doc(front + back), { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.pdf({ path: path.join(OUT, 'pdf', `${card.id}.pdf`), width: `${W + 2 * B}mm`, height: `${H + 2 * B}mm`, printBackground: true, preferCSSPageSize: true });
    for (const [side, html] of [['front', front], ['back', back]]) {
      await page.setContent(doc(html), { waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);
      // preview PNG is cropped to the trim size (no bleed)
      const clip = { x: B / 25.4 * 96, y: B / 25.4 * 96, width: W / 25.4 * 96, height: H / 25.4 * 96 };
      await page.screenshot({ path: path.join(OUT, 'png', `${card.id}-${side}.png`), clip });
    }
    console.log('built', card.id, card.url ? '' : '(no URL yet — QR placeholder)');
  }
  await page.setContent(guideHTML(), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: path.join(OUT, 'pdf', 'NFC-install-guide.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
  await browser.close();
})();
