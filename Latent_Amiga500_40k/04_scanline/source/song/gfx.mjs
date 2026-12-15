// Scanline art, all made by code: the LATENT logo (polygons, distance-field bevel, chrome face,
// outline and drop shadow, 4 bitplanes) and a 32x32 scroller font (the 5x7 font enlarged with
// rounded corners). Writes ../src/gfxdata.h and preview PNGs into ../../check/.
import { writeFileSync, mkdirSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { G } from './font57.mjs';

const here = dirname(fileURLToPath(import.meta.url));

// ---- tiny PNG writer for previews
function crc32(buf) { let c, crc = 0xffffffff; for (const b of buf) { c = (crc ^ b) & 0xff; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; crc = (crc >>> 8) ^ c; } return (crc ^ 0xffffffff) >>> 0; }
function png(w, h, rgb, scale = 2) {
  const W = w * scale, H = h * scale, raw = Buffer.alloc((W * 3 + 1) * H);
  for (let y = 0; y < H; y++) { raw[y * (W * 3 + 1)] = 0; for (let x = 0; x < W; x++) { const s = ((y / scale | 0) * w + (x / scale | 0)) * 3, d = y * (W * 3 + 1) + 1 + x * 3; raw[d] = rgb[s]; raw[d + 1] = rgb[s + 1]; raw[d + 2] = rgb[s + 2]; } }
  const chunk = (t, d) => { const b = Buffer.alloc(12 + d.length); b.writeUInt32BE(d.length, 0); b.write(t, 4); d.copy(b, 8); b.writeUInt32BE(crc32(b.subarray(4, 8 + d.length)), 8 + d.length); return b; };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(W, 0); ihdr.writeUInt32BE(H, 4); ihdr[8] = 8; ihdr[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}
const rgb12 = c => [((c >> 8) & 15) * 17, ((c >> 4) & 15) * 17, (c & 15) * 17];

// ---- logo geometry (units of 8 px, letters 7 units tall)
const U = 8, LW = 320, LH = 72, OX = 4, OY = 4;
const rect = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
const letters = [
  { w: 5, add: [rect(0, 0, 2, 7), rect(0, 5, 5, 7)] },                                         // L
  { w: 6, add: [[[0, 1.5], [1.5, 0], [4.5, 0], [6, 1.5], [6, 7], [4, 7], [4, 5], [2, 5], [2, 7], [0, 7]]],
    sub: [rect(2, 2, 4, 3.5)] },                                                              // A
  { w: 6, add: [rect(0, 0, 6, 2), rect(2, 0, 4, 7)] },                                         // T
  { w: 5, add: [rect(0, 0, 2, 7), rect(0, 0, 5, 2), rect(0, 2.75, 4, 4.25), rect(0, 5, 5, 7)] }, // E
  { w: 6, add: [rect(0, 0, 2, 7), rect(4, 0, 6, 7), [[0, 0], [2.6, 0], [6, 7], [3.4, 7]]] },       // N
  { w: 6, add: [rect(0, 0, 6, 2), rect(2, 0, 4, 7)] },                                         // T
];
function inPoly(px, py, poly) {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > py) !== (yj > py) && px < (xj - xi) * (py - yi) / (yj - yi) + xi) c = !c;
  }
  return c;
}
const mask = new Uint8Array(LW * LH);
{
  let ux = 0;
  for (const L of letters) {
    for (let y = 0; y < 7 * U; y++) for (let x = 0; x < L.w * U; x++) {
      let cov = 0;
      for (let sy = 0; sy < 4; sy++) for (let sx = 0; sx < 4; sx++) {
        const px = (x + (sx + 0.5) / 4) / U, py = (y + (sy + 0.5) / 4) / U;
        let inside = L.add.some(p => inPoly(px, py, p));
        if (inside && L.sub) inside = !L.sub.some(p => inPoly(px, py, p));
        cov += inside;
      }
      if (cov >= 8) mask[(OY + y) * LW + OX + ux * U + x] = 1;
    }
    ux += L.w + 1;
  }
}
// distance to the outside (chamfer 3-4), in pixels
const dist = new Float32Array(LW * LH);
for (let i = 0; i < LW * LH; i++) dist[i] = mask[i] ? 1e9 : 0;
for (let pass = 0; pass < 2; pass++) {
  const ys = pass ? [...Array(LH).keys()].reverse() : [...Array(LH).keys()];
  const xs = pass ? [...Array(LW).keys()].reverse() : [...Array(LW).keys()];
  const d = pass ? 1 : -1;
  for (const y of ys) for (const x of xs) {
    const i = y * LW + x; if (!mask[i]) continue;
    for (const [dx, dy, w] of [[d, 0, 1], [0, d, 1], [d, d, 1.4], [-d, d, 1.4]]) {
      const X = x + dx, Y = y + dy;
      const v = X < 0 || Y < 0 || X >= LW || Y >= LH ? 0 : dist[Y * LW + X];
      if (v + w < dist[i]) dist[i] = v + w;
    }
  }
}
const BEV = 5;
const at = (x, y) => (x < 0 || y < 0 || x >= LW || y >= LH) ? 0 : Math.min(dist[y * LW + x], BEV + 1);
const logo = new Uint8Array(LW * LH);
for (let y = 0; y < LH; y++) for (let x = 0; x < LW; x++) {
  const i = y * LW + x;
  if (mask[i]) {
    const d = dist[i];
    if (d <= BEV) {
      // outward normal = -grad(dist); light from the top left
      const gx = at(x + 1, y) - at(x - 1, y), gy = at(x, y + 1) - at(x, y - 1);
      const n = Math.hypot(gx, gy) || 1, s = (-gx * -0.6 + -gy * -0.8) / n;
      logo[i] = s > 0.55 ? 6 : s > 0.05 ? 5 : s > -0.5 ? 4 : 3;
    } else {
      const t = (y - OY) / (7 * U);
      logo[i] = t < 0.12 ? 15 : t < 0.24 ? 14 : t < 0.36 ? 13 : t < 0.46 ? 12 : t < 0.52 ? 11 : t < 0.58 ? 7 : t < 0.7 ? 8 : t < 0.84 ? 9 : 10;
    }
  } else {
    let edge = false;
    for (let dy = -1; dy <= 1 && !edge; dy++) for (let dx = -1; dx <= 1; dx++) { const X = x + dx, Y = y + dy; if (X >= 0 && Y >= 0 && X < LW && Y < LH && mask[Y * LW + X]) { edge = true; break; } }
    if (edge) logo[i] = 2;
    else if (x >= 4 && y >= 4 && mask[(y - 4) * LW + x - 4]) logo[i] = 1;
  }
}
const logo_pal = [0x000, 0x213, 0x101, 0x335, 0x668, 0xaac, 0xfff, 0x310, 0x631, 0x962, 0xca7, 0x79b, 0x9bd, 0xbce, 0xdef, 0xfff];

// ---- 32x32 font from the 5x7 glyphs: 6x4 px cells, blurred and thresholded (rounded corners)
const FW = 32, FH = 32, CW = 6, CHh = 4;
const fontChars = [];
for (let c = 32; c < 96; c++) fontChars.push(String.fromCharCode(c));
const font = [];
for (const ch of fontChars) {
  const g = G[ch] ?? [];
  const m = new Float32Array(FW * FH);
  g.forEach((row, ry) => [...row].forEach((v, rx) => {
    if (v !== '#') return;
    for (let y = 0; y < CHh; y++) for (let x = 0; x < CW; x++) m[(2 + ry * CHh + y) * FW + 1 + rx * CW + x] = 1;
  }));
  const blur = (src, horiz) => {
    const k = [0.06, 0.24, 0.4, 0.24, 0.06], out = new Float32Array(FW * FH);
    for (let y = 0; y < FH; y++) for (let x = 0; x < FW; x++) {
      let s = 0;
      for (let j = -2; j <= 2; j++) { const X = horiz ? x + j : x, Y = horiz ? y : y + j; if (X >= 0 && Y >= 0 && X < FW && Y < FH) s += src[Y * FW + X] * k[j + 2]; }
      out[y * FW + x] = s;
    }
    return out;
  };
  const b = blur(blur(m, true), false);
  const bits = new Uint8Array(FW * FH);
  for (let i = 0; i < FW * FH; i++) bits[i] = b[i] > 0.27 ? 1 : 0;
  font.push(bits);
}

// ---- output
const planes = (img, w, h, n) => {
  const out = [];
  for (let p = 0; p < n; p++) {
    const bytes = [];
    for (let y = 0; y < h; y++) for (let xb = 0; xb < w / 8; xb++) {
      let v = 0; for (let k = 0; k < 8; k++) v = (v << 1) | ((img[y * w + xb * 8 + k] >> p) & 1);
      bytes.push(v);
    }
    out.push(bytes);
  }
  return out;
};
// one definition (src/gfxdata.c defines GFXDATA_DEFINE), extern everywhere else: a static array
// in a header is duplicated in every file that includes it
const arr = (name, bytes, type = 'u8') =>
  `extern const ${type} ${name}[${bytes.length}];\n#ifdef GFXDATA_DEFINE\nconst ${type} ${name}[${bytes.length}] = {${bytes.join(',')}};\n#endif\n`;
let h = '// generated by song/gfx.mjs\n#pragma once\n';
h += `#define LOGO_W ${LW}\n#define LOGO_H ${LH}\n`;
h += arr('logo_bpl', planes(logo, LW, LH, 4).flat());
h += arr('logo_pal', logo_pal, 'u16');
h += `#define FONT32_FIRST 32\n#define FONT32_N ${font.length}\n`;
h += arr('font32', font.flatMap(bits => planes(bits, FW, FH, 1)[0]));
// 8x8 font: the 5x7 glyphs at x 1..5, y 0..6
const font8 = [];
for (const ch of fontChars) {
  const g = G[ch] ?? [];
  for (let y = 0; y < 8; y++) { const row = g[y] ?? ''; let v = 0; for (let x = 0; x < 5; x++) if (row[x] === '#') v |= 0x40 >> x; font8.push(v); }
}
h += arr('font8', font8);
writeFileSync(join(here, '../src/gfxdata.h'), h);

mkdirSync(join(here, '../../check'), { recursive: true });
const lrgb = new Uint8Array(LW * LH * 3);
for (let i = 0; i < LW * LH; i++) lrgb.set(i && logo[i] === 0 ? [40, 20, 60] : rgb12(logo_pal[logo[i]]), i * 3);
writeFileSync(join(here, '../../check/logo_preview.png'), png(LW, LH, lrgb, 3));
const cols = 16, rows = Math.ceil(font.length / cols), FWp = cols * FW, FHp = rows * FH, frgb = new Uint8Array(FWp * FHp * 3);
font.forEach((bits, n) => { for (let y = 0; y < FH; y++) for (let x = 0; x < FW; x++) if (bits[y * FW + x]) frgb.set([255, 230, 160], (((n / cols | 0) * FH + y) * FWp + (n % cols) * FW + x) * 3); });
writeFileSync(join(here, '../../check/font_preview.png'), png(FWp, FHp, frgb, 2));
console.log(`gfxdata.h: logo ${LW}x${LH}x4, font ${font.length} glyphs`);
