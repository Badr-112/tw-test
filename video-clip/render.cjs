// Renders index.html frame-by-frame with headless Chromium, then encodes MP4.
// usage: node render.js [out.mp4] [fps] [workers] [from] [to]
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs'), { execFileSync } = require('child_process');
(async () => {
  const out = path.resolve(process.argv[2] || 'game-night.mp4');
  const fps = +(process.argv[3] || 60), workers = +(process.argv[4] || 4);
  const framesDir = path.resolve(process.env.FRAMES_DIR || 'frames');
  fs.mkdirSync(framesDir, { recursive: true });
  const url = 'file://' + path.resolve(__dirname, 'index.html') + '?render';
  const browser = await chromium.launch();
  const pages = await Promise.all([...Array(workers)].map(async () => {
    const p = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.goto(url); await p.waitForFunction('window.READY === true'); return p;
  }));
  const dur = await pages[0].evaluate('window.DUR');
  const total = Math.round(dur * fps);
  const from = +(process.argv[5] || 0), to = +(process.argv[6] || total);
  let done = 0; const t0 = Date.now();
  await Promise.all(pages.map(async (p, w) => {
    for (let i = from + w; i < to; i += workers) {
      await p.evaluate(t => window.renderAt(t), i / fps);
      await p.screenshot({ path: path.join(framesDir, `f_${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 93 });
      if (++done % 60 === 0) console.log(`${done}/${to - from} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
  }));
  await browser.close();
  if (from === 0 && to === total) {
    execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(fps), '-i', path.join(framesDir, 'f_%05d.jpg'),
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: 'inherit' });
    console.log('wrote', out);
  }
})();
