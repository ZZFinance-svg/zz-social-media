// Renders reel.html frame by frame with Playwright and encodes the frames with ffmpeg (no background video:
// the night sky, snow and fireworks are drawn in the page).
// Usage: node render.js <out.mp4> [--tt] [--stills]
// --tt renders the short TikTok cut (reel.html#tt); default is the Instagram/YouTube cut (reel.html#ig).
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

(async () => {
  const out = process.argv[2] || 'reel.mp4';
  const stills = process.argv.includes('--stills');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const hash = process.argv.includes('--tt') ? '#tt' : '#ig';
  await page.goto('file://' + path.join(__dirname, 'reel.html') + hash);
  await page.evaluate(() => document.fonts.ready);
  const total = await page.evaluate(() => window.TOTAL);

  if (stills) {
    for (const f of [0, Math.round(total*0.28), Math.round(total*0.48), Math.round(total*0.7), Math.round(total*0.9), total-1]) {
      await page.evaluate(n => window.setFrame(n), f);
      await page.screenshot({ path: `${out}-f${f}.png` });
    }
    await browser.close();
    return;
  }

  const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'png', '-i', '-',
    '-frames:v', String(total), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', '-an', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < total; f++) {
    await page.evaluate(n => window.setFrame(n), f);
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
})();
