// Neighbouring 60 fps frames side by side, and the change between them.
//   node tools/motion.mjs <introDir> <out.jpg> <t> [frames=6] [stepFrames=1] [width=1280]
// HOLD='<JavaScript>' runs in the page first, for example to stop the camera: what still changes is noise and flicker.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { openDev } from './page.mjs';
const [, , dir, out, t, n = 6, step = 1, width = 1280] = process.argv;
const { browser, page } = await openDev(dir, width);
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'motion'));
try {
  if (process.env.HOLD) await page.evaluate(process.env.HOLD);
  await page.evaluate(t => warm(t, 50), +t - 1 / 60);
  for (let i = 0; i < n; i++) {
    const r = await page.evaluate((t, step) => {
      for (let k = step - 1; k >= 0; k--) fr(t - k / 60);
      const W = cv.width, H = cv.height, a = new Uint8Array(W * H * 4);
      gl.readPixels(0, 0, W, H, 6408, 5121, a);
      let sum = 0, big = 0;
      if (window.last) for (let i = 1; i < a.length; i += 4) { const e = Math.abs(a[i] - last[i]); sum += e; if (e > 24) big++; }
      window.last = a;
      return [cv.toDataURL('image/png').split(',')[1], (sum / W / H).toFixed(2), (big / W / H * 1e4).toFixed(1)];
    }, +t + i * step / 60, +step);
    fs.writeFileSync(path.join(tmp, i + '.png'), Buffer.from(r[0], 'base64'));
    if (i) console.log(`t=${t} frame ${i}: mean change ${r[1]}, pixels over 24: ${r[2]} per 10,000`);
  }
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(tmp, '%d.png'), '-vf', `tile=2x${Math.ceil(n / 2)}`, '-frames:v', '1', '-q:v', '2', out]);
} finally { fs.rmSync(tmp, { recursive: true }); await browser.close(); }
