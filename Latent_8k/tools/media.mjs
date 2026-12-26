// Contact sheet, hero stills and the 400x300 thumbnail in media/, all with one second of warm-up at 2560x1440.
//   node tools/media.mjs <introDir> <t1,...,t16> [hero times, a comma between them] [thumbnail time] [thumbnail shift 0..1 = .5]
import fs from 'node:fs';
import path from 'node:path';
import { openDev } from './page.mjs';
const [, , dir, sheetTimes, heroes = '', thumb, shift = .5] = process.argv;
const media = path.join(path.resolve(dir), 'media');
fs.mkdirSync(media, { recursive: true });
const { browser, page } = await openDev(dir, 2560);
const save = (name, url) => { fs.writeFileSync(path.join(media, name), Buffer.from(url.split(',')[1], 'base64')); console.log(name); };
const list = s => s.split(',').filter(Boolean).map(Number);
try {
  const times = list(sheetTimes);
  await page.evaluate(n => { window.sheet = document.createElement('canvas'); sheet.width = 1920; sheet.height = 270 * Math.ceil(n / 4); sheet.getContext('2d').imageSmoothingQuality = 'high'; }, times.length);
  for (const [i, t] of times.entries()) await page.evaluate((t, i) => { warm(t, 60); sheet.getContext('2d').drawImage(cv, i % 4 * 480, (i >> 2) * 270, 480, 270); }, t, i);
  save('contact_sheet.jpg', await page.evaluate(() => sheet.toDataURL('image/jpeg', .94)));
  for (const t of list(heroes)) save(`hero_${t}.jpg`, await page.evaluate(t => { warm(t, 60); return cv.toDataURL('image/jpeg', .95); }, t));
  if (thumb) save('pouet_400x300.jpg', await page.evaluate((t, shift) => {
    warm(t, 60);
    const c = document.createElement('canvas'), x = c.getContext('2d');
    c.width = 400; c.height = 300; x.imageSmoothingQuality = 'high'; x.drawImage(cv, -133 * shift, 0, 533, 300);
    return c.toDataURL('image/jpeg', .95);
  }, +thumb, +shift));
} finally { await browser.close(); }
