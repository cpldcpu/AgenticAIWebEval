// OFFSET: bit-exact model of the Amiga mix -> preview wav.
//   1. the replayer: voices (lead, top, bass, echo) run row by row, frame by frame, as the 68000 will
//   2. the mixer: per frame (tick of 226/228 bytes) the stream bytes of both sides, summed exactly as
//      the packed long adds would (a lane outside 0..255 is an error), then eor $80
//   3. Paula: stream on voices 0 (left) and 1 (right) at period 313, lead on 3 (left), top on 2
//      (right), each sample held for its period, volume 0..64, summed per side; the A500's RC
//      low-pass (4.5 kHz) on the output; 44.1 kHz.
// node render.mjs [--nofilter]
import { writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import * as S from './synth.mjs';
import { buildSong, ROWS, FRAMES, rowStartFrame, rowFrames, FX, SECTIONS } from './song.mjs';
import { buildBank, O, volTable, bassFor, BASS } from './bank.mjs';

const CCK = S.CCK, FCK = 71051, STREAM_FR = 227;
const vsin = [0, 3, 6, 9, 11, 13, 15, 16, 16, 16, 15, 13, 11, 9, 6, 3, 0, -3, -6, -9, -11, -13, -15, -16, -16, -16, -15, -13, -11, -9, -6, -3];

// ---------------------------------------------------------------- replayer voices
export function runVoice(ev, shift = 0) {
  const F = FRAMES + 8, per = new Uint16Array(F), vol = new Uint8Array(F), key = new Array(F).fill(null), note = new Int16Array(F), basePer = new Uint16Array(F);
  const st = { key: null, per: 0, vol: 0, fx: 0, par: 0, vph: 0, note: 0 };
  for (let row = 0; row < ROWS; row++) {
    const sr = row - shift, e = sr >= 0 ? ev[sr] : null, f0 = rowStartFrame(row), nf = rowFrames(row);
    for (let t = 0; t < nf; t++) {
      const f = f0 + t;
      if (t === 0 && e && !e.slot) {
        if (e.note === 0xff) { st.vol = 0; st.fx = 0; }
        else {
          st.fx = e.fx || 0; st.par = e.par || 0;
          if (e.note > 0) { st.key = e.ins; st.per = e.per; st.vol = e.vol; st.vph = 0; st.note = e.note; key[f] = e.ins; note[f] = e.note; basePer[f] = e.per; }
        }
      } else if (t > 0) {
        switch (st.fx) {
          case FX.SLIDE_UP: st.per = Math.max(124, st.per - st.par); break;
          case FX.SLIDE_DN: st.per = Math.min(1700, st.per + st.par); break;
          case FX.VIB: st.vph += 2; break;
          case FX.VOLDN: st.vol = Math.max(0, st.vol - st.par); break;
          case FX.VOLUP: st.vol = Math.min(64, st.vol + st.par); break;
        }
      }
      let p = st.per;
      if (st.fx === FX.VIB && p) p += (vsin[st.vph & 31] * st.par * (p >> 6)) >> 6;
      per[f] = p; vol[f] = st.vol;
    }
  }
  return { per, vol, key, note, basePer };
}

// ---------------------------------------------------------------- model
export function renderSong(opts = {}) {
  const song = buildSong(), bank = buildBank(song), by = new Map(bank.items.map(i => [i.name, i]));
  const { tr } = song;
  const lead = runVoice(tr.lead), top = runVoice(tr.top), bass = runVoice(tr.bass), echo = runVoice(tr.lead, 3);
  const vtBass = volTable(O.bass), vtEcho = volTable(O.echo);
  const tickStart = f => 2 * Math.round(f * STREAM_FR / 2);
  const NS = tickStart(FRAMES) + 600;
  const sL = new Int8Array(NS), sR = new Int8Array(NS);
  const stat = { overflow: 0, minLane: 255, maxLane: 0, cents: [] };

  // layer state
  let padBuf = null, pL = 0, pR = 0;
  const slot = { kick: null, snare: null, aux: null, keysL: null, keysR: null };
  let bs = null, bpos = 0, bstep = 0, blvl = 0, eb = null, epos = 0, estep = 0, elvl = 0, eon = false;
  const slotOff = { kick: O.kick, snare: O.snare, aux: O.aux, keysL: O.keys, keysR: O.keys };
  const rd = (it, idx) => {                         // the sample with its loop continued past the end (ECHO_PAD)
    const d = it.i8, n = d.length;
    if (idx < n) return d[idx];
    if (it.loopLen > 4) return d[it.loopStart + ((idx - it.loopStart) % it.loopLen)];
    return 0;
  };
  for (const it of bank.items) it.i8 = new Int8Array(it.data.buffer, it.data.byteOffset, it.data.length);

  let nextRow = 0;
  for (let f = 0; f < FRAMES; f++) {
    while (nextRow < ROWS && rowStartFrame(nextRow) <= f) {
      const row = nextRow++;
      const pe = tr.pad[row];
      if (pe) { if (pe.pad) { padBuf = by.get('pad:' + pe.pad); if (!padBuf) throw new Error('pad ' + pe.pad); pL = 0; pR = 2950; } else padBuf = null; }
      for (const t of ['kick', 'snare', 'aux']) { const e = tr[t][row]; if (e) { const it = by.get(`${t}:${e.slot}`); if (!it) throw new Error('slot ' + e.slot); slot[t] = { d: it.data, p: 0 }; } }
      const k = tr.keys[row];
      if (k) { const it = by.get('keys:' + k.chord); if (k.side !== 'R') slot.keysL = { d: it.data, p: 0 }; if (k.side !== 'L') slot.keysR = { d: it.data, p: 0 }; }
    }
    // bass and echo: frame-level control
    if (bass.key[f]) { bs = by.get('bass:' + bassFor(bass.note[f])); bpos = 0; bstep = Math.round(65536 * S.hz(bass.note[f]) / bs.rootHz);
      const cents = 1200 * Math.log2(bstep / 65536 * bs.rootHz / S.hz(bass.note[f])); stat.cents.push({ what: 'bass', f, cents }); }
    blvl = bass.vol[f] ? Math.min(15, bass.vol[f] >> 2) : 0;
    if (echo.key[f]) { const it = by.get('paula:' + echo.key[f]); if (it) { eb = it; epos = 0; eon = true; } }
    if (!eb || !echo.vol[f] || !echo.per[f]) eon = false;
    else if (eb) { estep = 2 * Math.floor(313 * 65536 / echo.per[f]); elvl = Math.min(15, echo.vol[f] >> 2); }

    const n0 = tickStart(f), n1 = tickStart(f + 1);
    for (let n = n0; n < n1; n += 2) {
      // bass / echo values for this pair
      let bv = O.bass, ev = O.echo;
      if (bs && blvl) { bv = vtBass[blvl * 256 + (rd(bs, bpos >>> 16) & 255)]; bpos += bstep; if ((bpos >>> 16) >= bs.i8.length) { if (bs.loopLen > 4) bpos -= bs.loopLen * 65536; else bs = null; } }
      if (eon) { ev = vtEcho[elvl * 256 + (rd(eb, epos >>> 16) & 255)]; epos += estep; if ((epos >>> 16) >= eb.i8.length) { if (eb.loopLen > 4) epos -= eb.loopLen * 65536; else eon = false; } }
      for (let q = 0; q < 2; q++) {
        let L = 8 + bv, R = bv + ev - O.echo + 0;               // L carries the echo offset as a constant
        R = bv + ev;
        if (padBuf) { L += padBuf.data[pL]; R += padBuf.data[pR]; if (++pL >= 5902) pL = 0; if (++pR >= 5902) pR = 0; } else { L += O.pad; R += O.pad; }
        for (const t of ['kick', 'snare', 'aux']) {
          const s = slot[t]; let v = slotOff[t];
          if (s) { if (s.p < s.d.length) v = s.d[s.p++]; else slot[t] = null; }
          L += v; R += v;
        }
        for (const t of ['keysL', 'keysR']) {
          const s = slot[t]; let v = O.keys;
          if (s) { if (s.p < s.d.length) v = s.d[s.p++]; else slot[t] = null; }
          if (t === 'keysL') L += v; else R += v;
        }
        if (L < 0 || L > 255 || R < 0 || R > 255) { stat.overflow++; if (stat.overflow < 4) console.error(`LANE OVERFLOW frame ${f} L=${L} R=${R}`); }
        stat.minLane = Math.min(stat.minLane, L, R); stat.maxLane = Math.max(stat.maxLane, L, R);
        sL[n + q] = (L ^ 0x80) << 24 >> 24; sR[n + q] = (R ^ 0x80) << 24 >> 24;
      }
    }
  }
  // note tuning: Paula tone notes, pads
  for (const trk of ['lead', 'top']) for (let row = 0; row < ROWS; row++) {
    const e = tr[trk][row]; if (!e || !e.note || e.note >= 0xfe || !e.per) continue;
    const it = by.get('paula:' + e.ins); if (!it || !it.N) continue;
    stat.cents.push({ what: trk + ' ' + e.ins, row, cents: 1200 * Math.log2(CCK / (it.N * e.per) / S.hz(e.note)) });
  }
  for (const it of bank.items) if (it.kind === 'pad') for (const q of it.notes) stat.cents.push({ what: it.name, cents: q.cents });
  const worst = stat.cents.reduce((a, c) => (Math.abs(c.cents) > Math.abs(a.cents) ? c : a), { cents: 0 });
  const med = (() => { const a = stat.cents.map(c => Math.abs(c.cents)).sort((x, y) => x - y); return a[a.length >> 1]; })();
  stat.worst = worst; stat.median = med;
  if (stat.overflow) throw new Error(`byte lane overflow: ${stat.overflow} samples`);
  if (Math.abs(worst.cents) > 8) throw new Error(`tuning error ${worst.cents.toFixed(1)} cents: ${JSON.stringify(worst)}`);

  // ------------------------------------------------------------ Paula
  const RF = 352800, dc = CCK / RF, DEC = 8;
  const total = Math.floor(FRAMES * FCK / dc) + 8, nOut = Math.floor(total / DEC);
  const oL = new Float32Array(nOut), oR = new Float32Array(nOut);
  const alpha = opts.nofilter ? 1 : 1 - Math.exp(-2 * Math.PI * 4500 / RF);
  const chans = [
    { v: lead, side: 0, it: null, idx: 0, acc: 0 },
    { v: top, side: 1, it: null, idx: 0, acc: 0 },
  ];
  const vs = new Float64Array(FRAMES + 2);
  for (let row = 0; row < ROWS; row++) { const f0 = rowStartFrame(row); for (let t = 0; t < rowFrames(row); t++) vs[f0 + t] = song.sv[row]; }
  const useS = !opts.only || opts.only.includes('stream'), useP = [!opts.only || opts.only.includes('lead'), !opts.only || opts.only.includes('top')];
  let fl = 0, fr = 0, accL = 0, accR = 0, jOut = 0, cnt = 0;
  for (let f = 0; f < FRAMES; f++) {
    const ja = Math.ceil(f * FCK / dc), jb = Math.min(total, Math.ceil((f + 1) * FCK / dc));
    for (const c of chans) {
      if (c.v.key[f]) { c.it = by.get('paula:' + c.v.key[f]) || null; c.idx = 0; c.acc = 0; }
      c.per = c.v.per[f]; c.vol = c.v.vol[f] / 64;
    }
    const sv = vs[f] / 64;
    for (let j = ja; j < jb; j++) {
      const c0 = j * dc, n = Math.floor(c0 / 313);
      let L = useS ? sL[n] * sv : 0, R = useS ? sR[n] * sv : 0;
      for (let k = 0; k < 2; k++) {
        const c = chans[k];
        if (!c.it || !c.per) continue;
        c.acc += dc;
        while (c.acc >= c.per) { c.acc -= c.per; c.idx++; if (c.idx >= c.it.loopStart + c.it.loopLen) c.idx = c.it.loopStart; }
        const v = useP[k] ? c.it.i8[c.idx] * c.vol : 0;
        if (k === 0) L += v; else R += v;
      }
      fl += alpha * (L - fl); fr += alpha * (R - fr);
      accL += fl; accR += fr;
      if (++cnt === DEC) { if (jOut < nOut) { oL[jOut] = accL / DEC / 256; oR[jOut] = accR / DEC / 256; jOut++; } accL = accR = 0; cnt = 0; }
    }
  }
  return { L: oL, R: oR, stat, song, bank, lead, top, bass, echo, sampleRate: RF / DEC, sL, sR, tickStart };
}

export function wavBytes(L, R, sr, from = 0, to = L.length) {
  const n = to - from, buf = Buffer.alloc(44 + n * 4);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 4, 4); buf.write('WAVEfmt ', 8); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20);
  buf.writeUInt16LE(2, 22); buf.writeUInt32LE(sr, 24); buf.writeUInt32LE(sr * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34);
  buf.write('data', 36); buf.writeUInt32LE(n * 4, 40);
  for (let i = 0; i < n; i++) {
    buf.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(L[from + i] * 32768))), 44 + i * 4);
    buf.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(R[from + i] * 32768))), 46 + i * 4);
  }
  return buf;
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop())) {
  const here = dirname(fileURLToPath(import.meta.url));
  const outDir = join(here, '../../check/song');
  mkdirSync(outDir, { recursive: true });
  const t0 = Date.now(), nofilter = process.argv.includes('--nofilter');
  const r = renderSong({ nofilter });
  if (process.argv.includes('--raw')) {                      // the stream bytes as the Amiga's rings must hold them (signed, from byte 0)
    const n = r.tickStart(FRAMES);
    writeFileSync(join(outDir, 'stream_L.bin'), Buffer.from(r.sL.buffer, 0, n)); writeFileSync(join(outDir, 'stream_R.bin'), Buffer.from(r.sR.buffer, 0, n));
    console.log('stream bytes', n);
  }
  const sr = r.sampleRate, tag = nofilter ? '_nofilter' : '';
  writeFileSync(join(outDir, `preview${tag}.wav`), wavBytes(r.L, r.R, Math.round(sr)));
  const tb = bar => Math.round(bar * 104 * 71051 / S.CCK * sr);
  writeFileSync(join(outDir, `preview_chorus${tag}.wav`), wavBytes(r.L, r.R, Math.round(sr), tb(24), tb(36)));
  writeFileSync(join(outDir, `preview_chorus2${tag}.wav`), wavBytes(r.L, r.R, Math.round(sr), tb(48), tb(60)));
  console.log(`rendered ${(r.L.length / sr).toFixed(1)} s at ${Math.round(sr)} Hz in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  console.log(`byte lanes ${r.stat.minLane}..${r.stat.maxLane} (no overflow); tuning: median ${r.stat.median.toFixed(2)} cents, worst ${r.stat.worst.cents.toFixed(1)} (${r.stat.worst.what})`);
}
