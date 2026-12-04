// Renders post.html: #post -> post.png (1080x1350), #story -> story.png (1080x1920).
// Usage: node render.js <outDir>   (then convert PNG -> JPEG with ffmpeg)
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const outDir = process.argv[2] || '.';
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 3400 } });
  await page.goto('file://' + path.join(__dirname, 'post.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.locator('#post').screenshot({ path: path.join(outDir, 'post.png') });
  await page.locator('#story').screenshot({ path: path.join(outDir, 'story.png') });
  await browser.close();
})();
