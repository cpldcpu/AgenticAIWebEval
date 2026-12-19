// Verify the actual offline release: size, network isolation, audio, timeline, end card and replay.
import { createRequire } from 'node:module';
import { statSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const puppeteer = createRequire(new URL('../tools/build.mjs', import.meta.url))('puppeteer-core');
const file = new URL('intro.html', import.meta.url);
const size = statSync(file).size;
console.log(size, 'bytes'); assert(size <= 8192);
const browser = await puppeteer.launch({
  executablePath: process.env.BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: 'new', protocolTimeout: 600000,
  args: ['--mute-audio', '--autoplay-policy=no-user-gesture-required', '--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']
});
try {
  const page = await browser.newPage(), errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('request', r => { if (/^https?:/.test(r.url())) errors.push(r.url()); });
  await page.evaluateOnNewDocument(() => {
    let time = 1; window.issues = [];
    const start = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function () {
      for (let c = 0; c < 2; c++) {
        const a = this.buffer.getChannelData(c); let peak = 0, bad = 0, tail = 0;
        if (a.length !== 2880000) issues.push('duration');
        for (let i = 0; i < a.length; i++) { if (!Number.isFinite(a[i])) bad++; peak = Math.max(peak, Math.abs(a[i])); }
        if (bad || !(peak > .3 && peak < 1)) issues.push('audio peak or NaN');
        for (let i = a.length - 2400; i < a.length; i++) tail = Math.max(tail, Math.abs(a[i]));
        window.tailPeak = Math.max(window.tailPeak || 0, tail);
        if (tail > .0001) issues.push('audible tail ' + tail);
      }
      window.audioState = this.context.state;
      return start.apply(this, arguments);
    };
    Object.defineProperty(AudioContext.prototype, 'currentTime', { get: () => time });
    const grid = document.createElement('canvas'), x = grid.getContext('2d', { willReadFrequently: true });
    grid.width = 2400; grid.height = 1620;
    window.inspect = async i => {
      time = 1 + i * .5 + .25;
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => {
        x.drawImage(C, i % 10 * 240, Math.floor(i / 10) * 135, 240, 135); r();
      })));
      if (i === 119) return grid.toDataURL('image/jpeg', .91);
    };
    window.finish = () => time += 65;
  });
  await page.goto(file.href);
  await page.waitForFunction(() => document.body.innerText.includes('CLICK'), { timeout: 120000 });
  const start = await page.evaluate(() => document.body.innerText);
  console.log(start); assert(start.includes('INTERFERENCE') && start.includes('CLICK TO ENTER') && start.includes('64 STEPS'));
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
  assert.deepEqual(errors, []); assert.deepEqual(await page.evaluate(() => window.issues), []);
  assert.equal(await page.evaluate(() => C.getContext('webgl2').getError()), 0);
  console.log('Start, 120 frames, end card, replay OK; audio state:', await page.evaluate(() => window.audioState), 'tail peak:', await page.evaluate(() => window.tailPeak));
} finally { await browser.close(); }
