// GPU cost per 60 Hz frame (6 substeps + render) at several points of the intro: node 72_phase_change/perf.mjs
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js';
const dir = path.dirname(fileURLToPath(import.meta.url));
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: 'new', protocolTimeout: 600000,
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
const page = await browser.newPage();
page.on('pageerror', e => console.log(e.message));
await page.evaluateOnNewDocument(() => { window.CAP = 1; });
await page.goto(pathToFileURL(path.join(dir, 'dev.html')).href);
await page.waitForFunction(() => window.fr, { timeout: 120000 });
for (const t of [5, 17, 30, 50, 65, 80, 92, 97]) {
  const r = await page.evaluate(t => {
    const px = new Uint8Array(4), sync = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    fr(t); gl.bindFramebuffer(gl.FRAMEBUFFER, null); sync();
    const t0 = performance.now(), n = 90;
    for (let i = 1; i <= n; i++) { fr(t + i / 60); gl.bindFramebuffer(gl.FRAMEBUFFER, null); sync(); }
    return (performance.now() - t0) / n;
  }, t);
  console.log('t=' + t, r.toFixed(1), 'ms/frame');
}
await browser.close();
