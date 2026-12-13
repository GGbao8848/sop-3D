import { chromium } from 'playwright-core';
import { startServer } from './server.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const start = Number(process.argv[2] || 96);
const end = Number(process.argv[3] || 114.2);
const outDir = process.env.OUT || path.join(root, 'frames_long');
const fps = 30;

const { server, port } = await startServer(0);
const browser = await chromium.launch({
  executablePath: CHROME, headless: true,
  args: ['--force-device-scale-factor=1', '--disable-dev-shm-usage', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--enable-zero-copy'],
});
const page = await browser.newPage({ viewport: { width: 1440, height: 1080 }, deviceScaleFactor: 1 });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: 'load' });
await page.waitForFunction('window.__ready === true', null, { timeout: 60000 });
fs.mkdirSync(outDir, { recursive: true });
const n = Math.round((end - start) * fps);
for (let i = 0; i < n; i++) {
  const t = start + i / fps;
  const idx = Math.round(t * fps);
  const file = path.join(outDir, `f${String(idx).padStart(5, '0')}.jpg`);
  await page.evaluate((tt) => window.renderFrame(tt), t);
  await page.screenshot({ path: file, clip: { x: 0, y: 0, width: 1440, height: 1080 }, type: 'jpeg', quality: 92 });
  if (i % 60 === 0) console.log(`frame ${i}/${n} t=${t.toFixed(2)}`);
}
await browser.close(); server.close();
console.log('done', n);
