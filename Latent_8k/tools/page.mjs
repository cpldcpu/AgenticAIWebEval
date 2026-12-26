// Shared by the test tools: opens dev.html (or another page) of an intro in headless Edge.
// BROWSER and BARGS choose another browser and its flags, as in capture.mjs.
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import puppeteer from 'puppeteer-core';

export const launch = (args = [], more = {}) => puppeteer.launch({
  executablePath: process.env.BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: 'new', protocolTimeout: 600000,
  args: [...(process.env.BARGS ? process.env.BARGS.split(' ') : ['--use-angle=d3d11', '--enable-gpu']), '--ignore-gpu-blocklist', ...args],
  ...more,
});

// before(page) runs ahead of loading, for hooks
export async function openDev(introDir, width = 1280, before) {
  if (!introDir) { console.log('usage: see the first lines of this tool'); process.exit(1); }
  const browser = await launch();
  try {
    const page = await browser.newPage();
    page.on('pageerror', e => console.log('ERROR', e.message));
    page.on('console', m => { if (m.type() === 'error') console.log(m.text().slice(0, 1500)); });
    await page.evaluateOnNewDocument((w, h) => { window.CAP = 1; window.CAPW = w; window.CAPH = h; window.AUD = 1; }, +width, Math.round(width * 9 / 16));
    if (before) await before(page);
    await page.goto(pathToFileURL(path.join(path.resolve(introDir), 'dev.html')).href);
    await page.waitForFunction(() => window.fr && window.cv, { timeout: 180000 });
    // warm(t, n): plays the n frames before t and then t, so that pictures built over several frames are complete
    await page.evaluate(() => {
      const px = new Uint8Array(4);
      window.finish = () => gl.readPixels(0, 0, 1, 1, 6408, 5121, px);
      window.warm = (t, n) => { for (let i = n; i >= 0; i--) { fr(Math.max(0, t - i / 60)); finish(); } };
    });
    return { browser, page };
  } catch (e) { await browser.close(); throw e; }
}
