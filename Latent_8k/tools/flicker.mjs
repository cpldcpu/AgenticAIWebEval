// Shimmer and pulsing, measured on the renderer's own pixels.
//   node tools/flicker.mjs <introDir> <t1,t2,...> [width=1920] [mapDir]
// frozen:  time stands still, so every change is shimmer. With mapDir, writes a map of where it is.
// playing: the same measure while time runs; includes real motion.
// patches: brightness of 16x16 blocks while playing, difference from a straight course over three frames. Finds large,
//          faint pulsing (haze, clouds) that per-pixel means hide. Moving leaves and falling snow show up here too.
import fs from 'node:fs';
import path from 'node:path';
import { openDev } from './page.mjs';
const [, , dir, list, width = 1920, mapDir] = process.argv;
const { browser, page } = await openDev(dir, width);
try {
  if (mapDir) fs.mkdirSync(mapDir, { recursive: true });
  for (const t of list.split(',').map(Number)) {
    const r = await page.evaluate(t => {
      const W = cv.width, H = cv.height, N = 12, a = [new Uint8Array(W * H * 4), new Uint8Array(W * H * 4)], out = {};
      for (const playing of [0, 1]) {
        for (let i = 60; i > 0; i--) { fr(playing ? Math.max(0, t - i / 60) : t); finish(); }
        const map = new Float32Array(W * H), bw = Math.ceil(W / 16), blocks = [];
        let sum = 0, big = 0;
        for (let k = 0; k < N; k++) {
          const now = a[k & 1], last = a[k & 1 ^ 1];
          fr(playing ? t + k / 60 : t);
          gl.readPixels(0, 0, W, H, 6408, 5121, now);
          if (k) for (let i = 0; i < W * H; i++) { const e = Math.abs(now[i * 4 + 1] - last[i * 4 + 1]); sum += e; if (e > 16) big++; map[i] += e / (N - 1); }
          if (playing) {
            const s = new Float32Array(bw * Math.ceil(H / 16)), c = new Float32Array(s.length);
            for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) { const j = (y >> 4) * bw + (x >> 4); s[j] += now[(y * W + x) * 4 + 1]; c[j]++; }
            blocks.push(s.map((v, j) => v / c[j]));
          }
        }
        out[playing ? 'playing' : 'frozen'] = `mean ${(sum / W / H / (N - 1)).toFixed(2)}, over 16: ${(big / W / H / (N - 1) * 1e4).toFixed(0)} per 10,000`;
        if (!playing) {
          const c = document.createElement('canvas'), x = c.getContext('2d'), I = new ImageData(W, H);
          for (let y = 0; y < H; y++) for (let X = 0; X < W; X++) { const v = map[(H - 1 - y) * W + X] * 12, j = (y * W + X) * 4; I.data[j] = v; I.data[j + 1] = v - 128; I.data[j + 2] = v - 255; I.data[j + 3] = 255; }
          c.width = W; c.height = H; x.putImageData(I, 0, 0); out.map = c.toDataURL('image/jpeg', .9).split(',')[1];
        } else {
          const p = [...blocks[0]].map((_, j) => {
            let s = 0;
            for (let i = 1; i < N - 1; i++) s += Math.abs(blocks[i - 1][j] - 2 * blocks[i][j] + blocks[i + 1][j]) / 2;
            return [s / (N - 2), j % bw * 16, H - ((j / bw | 0) + 1) * 16];
          }).sort((a, b) => b[0] - a[0]);
          out.patches = `over .5: ${p.filter(v => v[0] > .5).length}, over 1: ${p.filter(v => v[0] > 1).length} of ${p.length}, worst ` + p.slice(0, 4).map(v => `${v[0].toFixed(1)} at ${v[1]},${v[2]}`).join('; ');
        }
      }
      return out;
    }, t);
    if (mapDir) fs.writeFileSync(path.join(mapDir, `flicker_${t}.jpg`), Buffer.from(r.map, 'base64'));
    console.log(`t=${t}\n  frozen   ${r.frozen}\n  playing  ${r.playing}\n  patches  ${r.patches}`);
  }
} finally { await browser.close(); }
