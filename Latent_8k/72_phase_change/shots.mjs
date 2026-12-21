// Stills from one simulation run (PNG=1 writes hero_<t>.png, Q=0..2 picks a quality level and its resolution): node 72_phase_change/shots.mjs <outDir> t1,t2,... [width height]
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js';

const dir = path.dirname(fileURLToPath(import.meta.url));
const [out, list, w = 1920, h = 1080] = process.argv.slice(2);
const browser = await puppeteer.launch({
  executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: 'new', protocolTimeout: 600000,
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'],
});
const page = await browser.newPage();
let n = 0;
page.on('console', m => { if (n++ < 30) console.log('[page]', m.text().slice(0, 600)); });
page.on('pageerror', e => console.log('[pageerror]', e.message));
await page.evaluateOnNewDocument((w, h, q) => { window.CAP = 1; window.Q = q; if (q === undefined || q === null) { window.CAPW = w; window.CAPH = h; } }, +w, +h, process.env.Q === undefined ? null : +process.env.Q);
let t0 = Date.now();
await page.goto(pathToFileURL(path.join(dir, 'dev.html')).href);
await page.waitForFunction(() => window.fr, { timeout: 120000 });
console.log('init', Date.now() - t0, 'ms');
fs.mkdirSync(out, { recursive: true });
for (const t of list.split(',').map(Number)) {
  t0 = Date.now();
  const r = await page.evaluate((t, process_env_dbg, process_env_png) => {
    fr(t);
    const url = cv.toDataURL(process_env_png ? 'image/png' : 'image/jpeg', .92);
    return { url: url.split(',')[1], err: gl.getError(), sim: info(), dbg: process_env_dbg ? dbg() : '' };
  }, t, !!process.env.DBG, !!process.env.PNG);
  fs.writeFileSync(path.join(out, process.env.PNG ? 'hero_' + t + '.png' : 't' + t + '.jpg'), Buffer.from(r.url, 'base64'));
  console.log('t=' + t, 'substeps', r.sim, 'glError', r.err, Date.now() - t0, 'ms', r.dbg);
}
await browser.close();
