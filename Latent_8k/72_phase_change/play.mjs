// Real-time playback test of dev.html: does the simulation keep up with the song, end, and replay?
// node 72_phase_change/play.mjs
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js';
const dir = path.dirname(fileURLToPath(import.meta.url));
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: 'new', protocolTimeout: 600000,
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--window-size=1920,1080'] });
const page = await browser.newPage();
await page.setViewport({ width: 1920, height: 1080 });
page.on('pageerror', e => console.log('[pageerror]', e.message));
await page.goto(pathToFileURL(path.join(dir, 'dev.html')).href);
await page.waitForFunction(() => /CLICK/.test(document.body.innerText), { timeout: 120000 });
const wait = s => new Promise(r => setTimeout(r, s * 1000));
await page.mouse.click(400, 300);
const t0 = Date.now();
for (const at of [5, 20, 40, 60, 80, 100]) {
  await wait(at - (Date.now() - t0) / 1000);
  const sim = await page.evaluate(() => info());
  console.log('wall', ((Date.now() - t0) / 1000).toFixed(1), 's  simulated', (sim / 360).toFixed(1), 's');
}
await wait(105 - (Date.now() - t0) / 1000);
console.log('after the end, start screen back:', await page.evaluate(() => !!document.getElementById('P0')));
await page.mouse.click(400, 300);
await wait(4);
console.log('replay: simulated', (await page.evaluate(() => info()) / 360).toFixed(1), 's after 4 s');
await browser.close();
