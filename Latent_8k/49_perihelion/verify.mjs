// Verify the packed offline file:// release: <= 8192 bytes, 0 errors, 0 HTTP requests, 120 frames, end card, and replay.
import { createRequire } from 'node:module';
import { statSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';

const puppeteer = createRequire(new URL('../tools/build.mjs', import.meta.url))('puppeteer-core');
const file = new URL('intro.html', import.meta.url);
const size = statSync(file).size;
console.log(size, 'bytes');
assert(size <= 8192);

const browser = await puppeteer.launch({
  executablePath: process.env.BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: 'new',
  args: [...(process.env.BARGS ? process.env.BARGS.split(' ') : ['--use-angle=d3d11', '--enable-gpu']), '--ignore-gpu-blocklist', '--mute-audio']
});

try {
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('request', r => { if (/^https?:/.test(r.url())) errors.push(r.url()); });

  await page.evaluateOnNewDocument(() => {
    let time = 1;
    Object.defineProperty(AudioContext.prototype, 'currentTime', { get: () => time });
    const grid = document.createElement('canvas'), x = grid.getContext('2d', { willReadFrequently: true });
    grid.width = 2400;
    grid.height = 1620;
    window.inspect = async i => {
      time = 1 + i * .88 + .3;
      await new Promise(r => requestAnimationFrame(() => {
        x.drawImage(C, i % 10 * 240, Math.floor(i / 10) * 135, 240, 135);
        r();
      }));
      if (i === 119) return grid.toDataURL('image/jpeg', .91);
    };
    window.finish = () => time += 110;
  });

  await page.goto(file.href);
  await page.waitForFunction(() => document.body && document.body.innerText.includes('CLICK'), { timeout: 120000 });
  await page.mouse.click(100, 100);
  await page.waitForFunction(() => !document.getElementById('P0'));

  for (let i = 0; i < 120; i++) {
    const jpeg = await page.evaluate(i => window.inspect(i), i);
    if (jpeg && process.argv[2]) writeFileSync(process.argv[2], Buffer.from(jpeg.split(',')[1], 'base64'));
  }

  await page.evaluate(() => window.finish());
  await page.waitForFunction(() => document.body.innerText.includes('REPLAY'));
  await page.mouse.click(100, 100);
  await page.waitForFunction(() => !document.getElementById('P0'));
  assert.deepEqual(errors, []);
  console.log('Start, 120 frames, end card, replay OK');
} finally {
  await browser.close();
}
