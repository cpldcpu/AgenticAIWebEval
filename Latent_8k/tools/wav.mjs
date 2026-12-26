// The soundtrack as a 16-bit WAV at its own sample rate, its level, and the strongest pitch classes of every section.
//   node tools/wav.mjs <introDir> <out.wav> [sectionSeconds]
// If the page has an impulse response in window.ir, the sound goes through it, as in the intro.
// With sectionSeconds, prints the strongest pitches; CHORDS="Eb,Bb,Cm" writes the chord of each section next to them (repeats).
import fs from 'node:fs';
import { openDev } from './page.mjs';
const [, , dir, out, section] = process.argv;
const { browser, page } = await openDev(dir, 320);
try {
  const r = await page.evaluate(async () => {
    let a = audio, bad = 0, clip = 0, peak = 0;
    if (window.ir) {
      const o = new OfflineAudioContext(2, a.length, a.sampleRate), s = o.createBufferSource(), c = o.createConvolver();
      s.buffer = a; c.buffer = ir; s.connect(c).connect(o.destination); s.start(); a = await o.startRendering();
    }
    const pcm = new Int16Array(a.length * 2);
    for (let c = 0; c < 2; c++) {
      const d = a.getChannelData(Math.min(c, a.numberOfChannels - 1));
      for (let i = 0; i < d.length; i++) { const v = d[i], m = Math.abs(v); if (!isFinite(v)) bad++; if (m > 1) clip++; if (m > peak) peak = m; pcm[i * 2 + c] = Math.max(-1, Math.min(1, v)) * 32767; }
    }
    window.pcm = new Uint8Array(pcm.buffer);
    return { rate: a.sampleRate, seconds: a.length / a.sampleRate, bytes: window.pcm.length, peak: +peak.toFixed(3), clip, bad };
  });
  const parts = [];
  for (let o = 0; o < r.bytes; o += 3e6) parts.push(Buffer.from(await page.evaluate((o, n) => {
    const u = pcm.subarray(o, o + n); let s = '';
    for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768));
    return btoa(s);
  }, o, 3e6), 'base64'));
  const data = Buffer.concat(parts), h = Buffer.alloc(44);
  h.write('RIFF'); h.writeUInt32LE(36 + data.length, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(2, 22);
  h.writeUInt32LE(r.rate, 24); h.writeUInt32LE(r.rate * 4, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(data.length, 40);
  fs.writeFileSync(out, Buffer.concat([h, data]));
  console.log(`${r.seconds.toFixed(2)} s at ${r.rate} Hz, peak ${r.peak}, clipped samples ${r.clip}, broken samples ${r.bad}`);
  if (section) {
    const x = new Int16Array(data.buffer, data.byteOffset, data.length / 2), n = Math.round(section * r.rate), names = 'C Db D Eb E F Gb G Ab A Bb B'.split(' ');
    const chords = process.env.CHORDS ? process.env.CHORDS.split(',') : [];
    for (let j = 0; (j + 1) * n * 2 <= x.length; j++) {
      const a = j * n * 2, e = Array(12).fill(0); let q = 0;
      for (let i = 0; i < n; i++) q += x[a + i * 2] ** 2;
      // one narrow filter (Goertzel) for every note from C2 to B6
      for (let m = 36; m < 96; m++) {
        const c = 2 * Math.cos(2 * Math.PI * 440 * 2 ** ((m - 69) / 12) / r.rate); let s1 = 0, s2 = 0;
        for (let i = 0; i < n; i++) { const v = x[a + i * 2] * (.5 - .5 * Math.cos(2 * Math.PI * i / n)) + c * s1 - s2; s2 = s1; s1 = v; }
        e[m % 12] += Math.sqrt(Math.max(0, s1 * s1 + s2 * s2 - c * s1 * s2));
      }
      const top = e.map((v, i) => [v, names[i]]).sort((a, b) => b[0] - a[0]).slice(0, 5).map(v => v[1]).join(' ');
      console.log(`${(j * section).toFixed(1).padStart(6)} s  ${(chords.length ? chords[j % chords.length] : '').padEnd(6)} rms ${(Math.sqrt(q / n) / 32768).toFixed(3)}  ${top}`);
    }
  }
} finally { await browser.close(); }
