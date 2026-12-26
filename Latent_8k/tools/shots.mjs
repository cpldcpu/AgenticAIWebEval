// Stills with warm-up frames, for intros that build their picture over several frames.
//   node tools/shots.mjs <introDir> <out.jpg> <t1,t2,...> [width=1280] [columns=2] [warm=40]   one sheet
//   node tools/shots.mjs <introDir> <outDir/> <t1,t2,...> [width=1280]                          one file for each time
import fs from 'node:fs';
import path from 'node:path';
import { openDev } from './page.mjs';
const [, , dir, out, list, width = 1280, columns = 2, warmup = 40] = process.argv;
const single = !/\.\w+$/.test(out), times = list.split(',').map(Number);
const { browser, page } = await openDev(dir, width);
try {
  fs.mkdirSync(single ? out : path.dirname(path.resolve(out)), { recursive: true });
  const save = (file, url) => fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64'));
  await page.evaluate((n, cols) => {
    window.sheet = document.createElement('canvas');
    sheet.width = cv.width * cols; sheet.height = cv.height * Math.ceil(n / cols);
  }, single ? 1 : times.length, single ? 1 : Math.min(columns, times.length));
  for (const [i, t] of times.entries()) {
    const ms = await page.evaluate((t, i, warmup) => {
      const s = performance.now(); warm(t, warmup);
      const ms = (performance.now() - s) / (warmup + 1), cols = sheet.width / cv.width;
      sheet.getContext('2d').drawImage(cv, i % cols * cv.width, (i / cols | 0) * cv.height);
      return ms.toFixed(1);
    }, t, single ? 0 : i, +warmup);
    if (single) save(path.join(out, `t${t}.jpg`), await page.evaluate(() => sheet.toDataURL('image/jpeg', .95)));
    console.log('t=' + t, ms, 'ms/frame');
  }
  if (!single) save(out, await page.evaluate(() => sheet.toDataURL('image/jpeg', .92)));
} finally { await browser.close(); }
