// Renders reel.html frame by frame with Playwright and encodes an MP4 with ffmpeg.
// Usage: node render.js <out.mp4> [--tt|--fb] [--stills]
// --tt renders the short TikTok cut (reel.html#tt); --fb the long Facebook cut (reel.html#fb); default is the Instagram cut (reel.html#ig).
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

(async () => {
  const out = process.argv[2] || 'reel.mp4';
  const stills = process.argv.includes('--stills');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const hash = process.argv.includes('--tt') ? '#tt' : process.argv.includes('--fb') ? '#fb' : '#ig';
  await page.goto('file://' + path.join(__dirname, 'reel.html') + hash);
  await page.evaluate(() => document.fonts.ready);
  const total = await page.evaluate(() => window.TOTAL);

  if (stills) {
    for (const f of [Math.round(total*0.12), Math.round(total*0.33), Math.round(total*0.55), Math.round(total*0.78), total-1]) {
      await page.evaluate(n => window.setFrame(n), f);
      await page.screenshot({ path: `${out}-f${f}.png` });
    }
    await browser.close();
    return;
  }

  const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', '30', '-i', '-',
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', '-an', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < total; f++) {
    await page.evaluate(n => window.setFrame(n), f);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
})();
