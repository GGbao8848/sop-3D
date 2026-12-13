import { chromium } from 'playwright-core';
import { startServer } from './server.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';

const mode = process.argv[2] || 'stills';
const fps = Number(process.env.FPS || 30);
const start = Number(process.env.START || 0);
const end = Number(process.env.END || 46);
const quality = Number(process.env.Q || 92);
const outDir = process.env.OUT || path.join(root, 'frames');
const times = process.argv.slice(3).map(Number).filter((n) => !Number.isNaN(n));

const { server, port } = await startServer(0);
const browser = await chromium.launch({
  executablePath: CHROME,
  headless: true,
  args: [
    '--force-device-scale-factor=1',
    '--disable-dev-shm-usage',
    '--ignore-gpu-blocklist',
    '--enable-gpu-rasterization',
    '--enable-zero-copy',
  ],
});
const page = await browser.newPage({ viewport: { width: 1440, height: 1080 }, deviceScaleFactor: 1 });
page.on('console', (m) => { if (m.type() === 'error') console.log('[page]', m.text()); });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));

const t0 = Date.now();
await page.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: 'load' });
await page.waitForFunction('window.__ready === true', null, { timeout: 60000 });
console.log(`ready in ${((Date.now() - t0) / 1000).toFixed(2)}s`);

async function shoot(t, file) {
  await page.evaluate((tt) => window.renderFrame(tt), t);
  await page.screenshot({ path: file, clip: { x: 0, y: 0, width: 1440, height: 1080 }, type: 'jpeg', quality });
}

if (mode === 'stills') {
  fs.mkdirSync(outDir, { recursive: true });
  const list = times.length ? times : [0, 3, 6, 9, 13, 18, 21, 25, 28, 31, 35, 39, 42, 45];
  for (const t of list) {
    const file = path.join(outDir, `t${String(t).replace('.', '_')}.jpg`);
    const s = Date.now();
    await shoot(t, file);
    console.log(`${file}  ${Date.now() - s}ms`);
  }
} else {
  fs.mkdirSync(outDir, { recursive: true });
  const n = Math.round((end - start) * fps);
  const s0 = Date.now();
  for (let i = 0; i < n; i++) {
    const t = start + i / fps;
    const file = path.join(outDir, `f${String(i).padStart(5, '0')}.jpg`);
    if (fs.existsSync(file)) continue;
    await shoot(t, file);
    if (i % 30 === 0) {
      const el = (Date.now() - s0) / 1000;
      const per = el / (i + 1);
      console.log(`frame ${i}/${n}  t=${t.toFixed(2)}  ${per.toFixed(3)}s/frame  eta ${((n - i) * per / 60).toFixed(1)}min`);
    }
  }
  console.log(`done ${n} frames in ${((Date.now() - s0) / 60000).toFixed(1)}min`);
}

await browser.close();
server.close();
