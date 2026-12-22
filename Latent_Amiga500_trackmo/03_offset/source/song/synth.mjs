// OFFSET instruments: float DSP, no external samples. Everything is generated from formulas.
//
// Two families:
//   stream sounds   rendered at the stream rate RS (11,332 Hz) as float, quantised by bank.mjs to unsigned
//                   bytes with the layer's offset: pads, keys, kicks, snares, aux, bass notes
//   Paula sounds    signed 8-bit samples that Paula plays itself at a period (min 124): the lead
//                   instruments (loops of whole cycles) and the top instruments (hats, ...)
export const CCK = 3546895;
export const STP = 313;
export const RS = CCK / STP;                 // 11,332 Hz stream rate
export const FRM = 227;                      // stream samples a frame
export const BEAT = 26 * FRM;                // 5,902 samples
export const HALF = BEAT / 2;                // 2,951
const TAU = Math.PI * 2;
export const hz = m => 440 * 2 ** ((m - 69) / 12);

// ---------------------------------------------------------------- DSP primitives
export function rng(seed) {
  let s = (seed >>> 0) || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 2147483648 - 1; };
}
export const peakOf = x => { let m = 0; for (let i = 0; i < x.length; i++) { const a = Math.abs(x[i]); if (a > m) m = a; } return m; };
export function norm(x, p = 1) { const m = peakOf(x) || 1; for (let i = 0; i < x.length; i++) x[i] *= p / m; return x; }
const sm = u => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u));
function noise(n, seed) { const r = rng(seed), y = new Float64Array(n); for (let i = 0; i < n; i++) y[i] = (r() + r()) * 0.5; return y; }

function coef(type, fs, f0, Q) {
  const w = TAU * f0 / fs, c = Math.cos(w), s = Math.sin(w), al = s / (2 * Q);
  let b0, b1, b2;
  if (type === 'lp') { b0 = (1 - c) / 2; b1 = 1 - c; b2 = b0; }
  else if (type === 'hp') { b0 = (1 + c) / 2; b1 = -(1 + c); b2 = b0; }
  else { b0 = al; b1 = 0; b2 = -al; }       // 'bp': 0 dB peak
  const a0 = 1 + al;
  return [b0 / a0, b1 / a0, b2 / a0, -2 * c / a0, (1 - al) / a0];
}
export function filt(x, type, fs, f0, Q = 0.7071) {
  const [b0, b1, b2, a1, a2] = coef(type, fs, Math.min(f0, fs * 0.49), Q);
  const y = new Float64Array(x.length);
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  for (let i = 0; i < x.length; i++) {
    const v = b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
    x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v;
  }
  return y;
}
// windowed-sinc rate conversion (down: low-passes at 0.45 of the new rate)
export function resample(x, fin, fout, cut = 0.45) {
  const ratio = fin / fout, n = Math.floor(x.length / ratio);
  const fc = Math.min(0.5, cut * fout / fin);
  const half = Math.ceil(9 / (2 * fc));
  const y = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const t = i * ratio, c = Math.floor(t);
    let acc = 0;
    for (let k = c - half + 1; k <= c + half; k++) {
      if (k < 0 || k >= x.length) continue;
      const d = t - k, u = TAU * fc * d;
      const w = 0.42 + 0.5 * Math.cos(Math.PI * d / half) + 0.08 * Math.cos(2 * Math.PI * d / half);
      acc += x[k] * (d === 0 ? 2 * fc : Math.sin(u) / (Math.PI * d)) * w;
    }
    y[i] = acc;
  }
  return y;
}
function fadeOut(x, n) { const L = x.length; for (let i = 0; i < n && i < L; i++) x[L - 1 - i] *= 0.5 - 0.5 * Math.cos(Math.PI * i / n); return x; }
function sat(x, drive) { const k = Math.tanh(drive); for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i] * drive) / k; return x; }
function even(x) { return x.length & 1 ? x.subarray(0, x.length - 1) : x; }
function conv(x, ir, mix) {                     // add a room: x + mix * (x * ir)
  const y = new Float64Array(x.length);
  for (let i = 0; i < x.length; i++) {
    let a = 0;
    const lim = Math.min(ir.length, i + 1);
    for (let k = 0; k < lim; k++) a += x[i - k] * ir[k];
    y[i] = x[i] + mix * a;
  }
  return y;
}
function roomIR(fs, tau, len, seed, brightHz) {
  const n = Math.floor(len * fs), r = noise(n, seed);
  for (let i = 0; i < n; i++) r[i] *= Math.exp(-i / fs / tau) * Math.min(1, i / (0.004 * fs));
  return filt(r, 'lp', fs, brightHz, 0.7);
}

// ---------------------------------------------------------------- stream: drums
const OV = 4;
export function kick(o) {
  const fs = RS * OV, n = Math.floor(o.len * fs), y = new Float64Array(n), r = rng(11);
  let ph = 0;
  for (let i = 0; i < n; i++) {
    const t = i / fs, f = o.f1 + (o.f0 - o.f1) * Math.exp(-t / o.tf);
    ph += TAU * f / fs;
    const a = Math.min(1, t / 0.0006) * Math.exp(-t / o.ta);
    y[i] = Math.sin(ph) * a + (o.click || 0) * r() * Math.exp(-t / 0.0025);
  }
  sat(y, o.drive || 2);
  fadeOut(y, Math.floor(0.03 * fs));
  return norm(even(resample(y, fs, RS)));
}
export function thud(len = 0.34) {              // press thud: low whump plus paper/mechanism clunk
  const fs = RS * OV, n = Math.floor(len * fs), y = new Float64Array(n), r = noise(n, 5);
  const nb = filt(r, 'bp', fs, 420, 0.9);
  let ph = 0;
  for (let i = 0; i < n; i++) {
    const t = i / fs, f = 38 + 70 * Math.exp(-t / 0.05);
    ph += TAU * f / fs;
    y[i] = Math.sin(ph) * Math.exp(-t / 0.11) + 0.85 * nb[i] * Math.exp(-t / 0.035) + 0.5 * Math.sin(TAU * 160 * t) * Math.exp(-t / 0.03);
  }
  sat(y, 1.8); fadeOut(y, Math.floor(0.04 * fs));
  return norm(even(resample(y, fs, RS)));
}
export function snare(o) {
  const fs = RS * OV, n = Math.floor(o.len * fs), y = new Float64Array(n);
  const nz = filt(filt(noise(n, o.seed), 'hp', fs, 700), 'bp', fs, o.nf, 0.55);
  let ph = 0;
  for (let i = 0; i < n; i++) {
    const t = i / fs, f = o.body * (1 + 0.25 * Math.exp(-t / 0.02));
    ph += TAU * f / fs;
    y[i] = nz[i] * Math.min(1, t / 0.0004) * Math.exp(-t / o.tn) * o.nmix + Math.sin(ph) * Math.exp(-t / 0.055) * 0.8 + 0.35 * Math.sin(ph * 1.62) * Math.exp(-t / 0.035);
  }
  let d = even(resample(y, fs, RS));
  d = conv(d, roomIR(RS, o.room, 0.3, o.seed + 3, 4200), o.roomMix);
  sat(d, 1.6); fadeOut(d, 200);
  return norm(d);
}
export function clap() {
  const fs = RS * OV, n = Math.floor(0.34 * fs), y = new Float64Array(n);
  const nz = filt(filt(noise(n, 77), 'hp', fs, 800), 'bp', fs, 1700, 0.9);
  const bursts = [0, 0.0105, 0.021, 0.034];
  for (let i = 0; i < n; i++) {
    const t = i / fs; let e = 0;
    for (let b = 0; b < bursts.length; b++) {
      const u = t - bursts[b];
      if (u >= 0) e += (b === 3 ? 1 : 0.55) * Math.min(1, u / 0.0005) * Math.exp(-u / (b === 3 ? 0.075 : 0.007));
    }
    y[i] = nz[i] * e;
  }
  let d = even(resample(y, fs, RS));
  d = conv(d, roomIR(RS, 0.09, 0.25, 99, 3800), 0.4);
  sat(d, 1.5); fadeOut(d, 200);
  return norm(d);
}
export function rim() {
  const fs = RS * OV, n = Math.floor(0.09 * fs), y = new Float64Array(n), z = noise(n, 31);
  for (let i = 0; i < n; i++) {
    const t = i / fs;
    y[i] = (Math.sin(TAU * 1640 * t) * 0.7 + Math.sin(TAU * 3120 * t) * 0.4 + Math.sin(TAU * 480 * t) * 0.8) * Math.exp(-t / 0.011) + z[i] * 0.5 * Math.exp(-t / 0.003);
  }
  fadeOut(y, 40);
  return norm(even(resample(y, fs, RS)));
}
export function clank(len = 0.2) {              // press clank: metal bar, inharmonic
  const fs = RS * OV, n = Math.floor(len * fs), y = new Float64Array(n), z = filt(noise(n, 61), 'bp', fs, 3100, 0.8);
  const P = [[640, 1, 0.07], [931, 0.8, 0.055], [1480, 0.75, 0.05], [2190, 0.6, 0.04], [3350, 0.45, 0.03], [4460, 0.3, 0.02]];
  for (let i = 0; i < n; i++) {
    const t = i / fs; let s = 0;
    for (const [f, a, tau] of P) s += a * Math.sin(TAU * f * t + 0.6 * Math.sin(TAU * f * 0.37 * t)) * Math.exp(-t / tau);
    y[i] = s + z[i] * 0.9 * Math.exp(-t / 0.006);
  }
  sat(y, 1.4); fadeOut(y, Math.floor(0.03 * fs));
  return norm(even(resample(y, fs, RS)));
}

// ---------------------------------------------------------------- stream: aux
function metalNoise(n, fs, seed, nPart, lo, hi, tau, mixNoise) {
  const r = rng(seed), P = [];
  for (let i = 0; i < nPart; i++) P.push([lo + (hi - lo) * (r() + 1) / 2, 0.4 + 0.6 * (r() + 1) / 2, (r() + 1) * Math.PI]);
  const z = filt(noise(n, seed + 1), 'hp', fs, 1500);
  const y = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const t = i / fs; let s = 0;
    for (const [f, a, p] of P) s += a * Math.sin(TAU * f * t + p + 2 * Math.sin(TAU * f * 0.53 * t));
    y[i] = s * (1 - mixNoise) / Math.sqrt(nPart) * 2.2 + z[i] * mixNoise * 2;
  }
  return y;
}
export function crash(len = 0.8) {
  const fs = RS * OV, n = Math.floor(len * fs), y = metalNoise(n, fs, 21, 14, 1800, 7500, 0, 0.5);
  for (let i = 0; i < n; i++) { const t = i / fs; y[i] *= Math.min(1, t / 0.0008) * (0.65 * Math.exp(-t / 0.42) + 0.35 * Math.exp(-t / 0.07)); }
  fadeOut(y, Math.floor(0.08 * fs));
  return norm(even(resample(y, fs, RS)));
}
export function revCrash(len = 0.72) {
  const c = crash(len + 0.1), n = Math.floor(len * RS) & ~1, y = new Float64Array(n);
  for (let i = 0; i < n; i++) y[i] = c[Math.min(c.length - 1, n - 1 - i)] * Math.pow(i / n, 0.5);
  for (let i = 0; i < 24; i++) y[i] *= i / 24;
  return norm(y);
}
export function hiss(len = 0.36) {              // paper hiss: band noise, slow swell and fall
  const fs = RS * OV, n = Math.floor(len * fs);
  const z = filt(filt(noise(n, 91), 'bp', fs, 3300, 0.5), 'hp', fs, 1800);
  for (let i = 0; i < n; i++) { const u = i / n; z[i] *= Math.sin(Math.PI * Math.pow(u, 0.6)) ** 1.5; }
  fadeOut(z, 100);
  return norm(even(resample(z, fs, RS)));
}
export function impact(len = 0.26) {           // press impact: sub drop and a body knock
  const fs = RS * OV, n = Math.floor(len * fs), y = new Float64Array(n), z = filt(noise(n, 13), 'lp', fs, 900);
  let ph = 0;
  for (let i = 0; i < n; i++) {
    const t = i / fs; ph += TAU * (34 + 90 * Math.exp(-t / 0.06)) / fs;
    y[i] = Math.sin(ph) * Math.exp(-t / 0.12) + z[i] * 1.2 * Math.exp(-t / 0.05);
  }
  sat(y, 1.6); fadeOut(y, Math.floor(0.04 * fs));
  return norm(even(resample(y, fs, RS)));
}

// ---------------------------------------------------------------- stream: pads and keys
const cosCache = new Map();
function cosTable(L) { if (!cosCache.has(L)) { const t = new Float64Array(L); for (let i = 0; i < L; i++) t[i] = Math.cos(TAU * i / L); cosCache.set(L, t); } return cosCache.get(L); }
// one-beat loop: every partial has a whole number of cycles in BEAT samples (so it closes). Three
// voices a cycle apart per note: a chorus. depth > 0: a duck at every eighth (period HALF, so the
// right side, reading half a loop later, ducks together with the left).
export function padNoteInfo(m) { const T = BEAT / RS, f = hz(m), n = Math.round(f * T); return { m, n, cents: 1200 * Math.log2(n / T / f) }; }
export function pad(notes, o = {}) {
  const L = BEAT, T = L / RS, fc = o.fc || 2600, tbl = cosTable(L), out = new Float64Array(L), r = rng(o.seed || 7);
  for (const m of notes) {
    const n = padNoteInfo(m).n;
    for (const [dn, a] of [[-1, 0.5], [0, 1], [1, 0.5]]) {
      const nv = n + dn;
      for (let h = 1; nv * h / T < 5300; h++) {
        const fh = nv * h / T;
        let amp = a / h ** 0.9 / Math.sqrt(1 + (fh / fc) ** 4);
        amp *= 1 + (o.res || 0) * Math.exp(-(((fh - fc) / (fc * 0.4)) ** 2));
        const ph = Math.floor((r() + 1) / 2 * L), k = nv * h;
        for (let i = 0; i < L; i++) out[i] += amp * tbl[(k * i + ph) % L];
      }
    }
  }
  norm(out); sat(out, o.drive || 1.7);
  { // rotate the loop to start at a zero crossing: chord changes then step less
    let b = 0, bv = 9; for (let i = 0; i < L; i++) { const v = Math.abs(out[i]); if (out[i] <= 0 && out[(i + 1) % L] > 0 && v < bv) { bv = v; b = i; } }
    const rot = new Float64Array(L); for (let i = 0; i < L; i++) rot[i] = out[(i + b) % L]; out.set(rot);
  }
  if (o.depth) for (let i = 0; i < L; i++) { const tt = (i % HALF) / RS; out[i] *= 1 - o.depth * sm(tt / 0.0025) * Math.exp(-tt / (o.tau || 0.07)); }
  return norm(out);
}
export function keys(notes, o = {}) {
  const fs = RS * OV, N = 4080, n = N * OV, y = new Float64Array(n);
  notes.forEach((m, j) => {
    const f = hz(m), a = 1 - 0.07 * j, io = o.index || 2.6;
    for (let i = 0; i < n; i++) {
      const t = i / fs, idx = io * Math.exp(-t / 0.075) + 0.3;
      const body = Math.sin(TAU * f * t + idx * Math.sin(TAU * f * t));
      const tine = 0.5 * Math.exp(-t / 0.022) * Math.sin(TAU * f * 14 * t + 1.1 * Math.sin(TAU * f * t));
      const bark = 0.4 * Math.exp(-t / 0.04) * Math.sin(TAU * f * 3 * t + 0.8 * Math.sin(TAU * f * 3 * t));
      y[i] += a * (body + tine + bark) * (1 - Math.exp(-t / 0.0012)) * (0.5 * Math.exp(-t / 0.3) + 0.5 * Math.exp(-t / 0.07));
    }
  });
  fadeOut(y, Math.floor(0.05 * fs));
  sat(y, o.drive || 1.5);
  return norm(even(resample(y, fs, RS)));
}

// ---------------------------------------------------------------- stream: bass multisamples
// Source rate RS/2 (the mixer writes each source sample twice). A pluck decaying into a sustain,
// then a loop of exactly one cycle. 'root' is the pitch of the stored cycle.
export const BASS_RATE = RS / 2;
export function bassSample(rootHz, hmaxHz, o = {}) {
  const N = Math.round(BASS_RATE / rootHz), fr = BASS_RATE / N;       // loop length, exact root
  const Hm = Math.min(Math.floor(hmaxHz / fr), 40);
  const cyc = o.cycles || 22;                                        // pluck: whole cycles
  const A = cyc * N, y = new Float64Array(A + N);
  const steady = h => (h === 1 ? 0.65 : 0.5 / h ** 0.45 / (1 + 0.04 * h));
  const r = noise(A + N, 3);
  for (let i = 0; i < A + N; i++) {
    const c = Math.min(i, A) / N;                                    // cycles, frozen into the loop
    const t = c / fr;
    let s = 0;
    for (let h = 1; h <= Hm; h++) {
      const st = steady(h), tauh = 0.11 / (1 + 0.35 * h);
      const a = (1 / h ** 0.8) * (st * h ** 0.8 + (1 - st * h ** 0.8) * Math.exp(-t / tauh) * (o.pluck || 1));
      s += a * Math.sin(TAU * h * i / N);
    }
    const click = i < A ? 0.5 * r[i] * Math.exp(-i / (0.004 * BASS_RATE)) : 0;
    y[i] = s + click;
  }
  const p = norm(y);
  const data = new Int8Array(p.length);
  for (let i = 0; i < p.length; i++) data[i] = Math.max(-127, Math.min(127, Math.round(p[i] * 127)));
  return { data, N, root: fr, loopStart: A, loopLen: N };
}

// ---------------------------------------------------------------- Paula instruments
// Tone instruments: [attack][one cycle], N samples a cycle, the loop is the last cycle. The
// period for a note is CCK / (N f); the variant is chosen so that the period is >= 124.
export const TONE_VARIANTS = [{ N: 64, lo: 0, hi: 69 }, { N: 32, lo: 70, hi: 81 }, { N: 16, lo: 82, hi: 127 }];
export const PAULA_DEFS = [
  { name: 'mallet', tone: 1, cycles: 12 }, { name: 'brass', tone: 1, cycles: 12 }, { name: 'clav', tone: 1, cycles: 12 },
  { name: 'whistle', tone: 1, cycles: 12 }, { name: 'bell', tone: 1, cycles: 24 }, { name: 'glock', tone: 1, cycles: 16 },
  { name: 'hat_c', per: 124 }, { name: 'hat_o', per: 124 }, { name: 'shaker', per: 140 }, { name: 'tamb', per: 124 },
  { name: 'ride', per: 150 }, { name: 'riser', per: 200 },
];
export function toneVariant(note) { return TONE_VARIANTS.find(v => note >= v.lo && note <= v.hi); }
// -> { key, period } for a note of an instrument (throws when the period would go below 124)
export function paulaFor(name, note) {
  const d = PAULA_DEFS.find(x => x.name === name);
  if (!d) throw new Error('no instrument ' + name);
  if (!d.tone) return { key: name, period: d.per };
  const v = toneVariant(note), p = Math.round(CCK / (v.N * hz(note)));
  if (p < 124) throw new Error(`${name} note ${note}: period ${p} < 124`);
  return { key: `${name}${v.N}`, period: p };
}
const sm01 = x => sm(x);
function toneCycle(name, N, cycles) {
  const A = cycles * N, y = new Float64Array(A + N), Hmax = Math.floor((N - 1) / 2);
  // steady state amplitudes per harmonic, transient pieces per instrument
  const steady = { mallet: h => (h === 1 ? 1 : h === 2 ? 0.2 : h === 3 ? 0.07 : 0),
    brass: h => (h ** -0.72) * (1 + 1.4 * Math.exp(-(((h - 4) / 2) ** 2))),
    clav: h => Math.abs(Math.sin(Math.PI * h * 0.27)) / h * (1 + 0.6 * (h > 2 && h < 9)),
    whistle: h => (h === 1 ? 1 : h === 2 ? 0.07 : h === 3 ? 0.03 : 0),
    bell: h => (h === 1 ? 0.8 : h === 2 ? 0.14 : h === 3 ? 0.05 : 0),
    glock: h => (h === 1 ? 0.8 : h === 2 ? 0.12 : 0) }[name];
  const burst = { mallet: [[3.93, 0.9, 3], [9.9, 0.4, 1.3]], whistle: [[2.7, 0.3, 1.6], [3.4, 0.2, 1.2]], clav: [],
    brass: [], bell: [[2.0, 0.5, 14], [2.76, 0.7, 7], [5.4, 0.45, 3.5], [8.93, 0.3, 1.8]],
    glock: [[2.76, 0.55, 6], [5.4, 0.4, 3], [8.93, 0.25, 1.5]] }[name];
  const bonus = { mallet: c => 1 + 1.4 * Math.exp(-c / 3), whistle: c => 1, bell: c => 1 + 0.9 * Math.exp(-c / 10), glock: c => 1 + 0.9 * Math.exp(-c / 5),
    clav: c => 1, brass: c => 1 }[name];
  for (let i = 0; i < A + N; i++) {
    const c = i / N, w = sm01(c / cycles), cc = Math.min(c, cycles);
    let s = 0;
    for (let h = 1; h <= Hmax; h++) {
      const base = steady(h);
      if (!base) continue;
      let a = base;
      if (name === 'brass' && h > 1) a = base * (1 - 0.7 * Math.exp(-c * 0.5));
      else if (name === 'clav' && h > 3) a = base * (1 + 1.4 * Math.exp(-c / 3));
      else if (h === 1 && (name === 'mallet' || name === 'bell' || name === 'glock')) a = base * bonus(cc);
      const aa = c >= cycles ? base : base + (a - base) * (1 - w);
      s += aa * Math.sin(TAU * h * i / N);
    }
    for (const [ratio, a, tc] of burst) {
      if (ratio >= N / 2 - 0.6) continue;
      s += a * Math.exp(-c / tc) * (1 - w) * Math.sin(TAU * ratio * i / N);
    }
    y[i] = s;
  }
  // onset ramp for the sustained instruments (brass, whistle): a few samples
  if (name === 'brass' || name === 'whistle') for (let i = 0; i < N * 2; i++) y[i] *= sm(i / (N * 2));
  const p = norm(y), data = new Int8Array(y.length);
  for (let i = 0; i < y.length; i++) data[i] = Math.round(p[i] * 127);
  return { data, loopStart: A, loopLen: N };
}
// percussive Paula samples at their native period; ends with a short silent loop
function percData(name, per) {
  const rate = CCK / per, fs = rate * 4;
  const seg = (sec, f) => { const n = Math.floor(sec * fs), y = new Float64Array(n); f(y, n); return y; };
  let y;
  if (name === 'hat_c' || name === 'hat_o') {
    const open = name === 'hat_o', tau = open ? 0.05 : 0.011;
    y = seg(open ? 0.19 : 0.052, (y, n) => {
      const z = filt(noise(n, open ? 4 : 3), 'hp', fs, 5200, 0.8), fr = [263, 400, 421, 474, 587, 845].map(f => f * 6.2);
      for (let i = 0; i < n; i++) {
        const t = i / fs; let m = 0;
        for (const f of fr) m += Math.sign(Math.sin(TAU * f * t));
        y[i] = (z[i] * 1.3 + m / 7) * Math.min(1, t / 0.0003) * (open ? 0.55 * Math.exp(-t / tau) + 0.45 * Math.exp(-t / 0.012) : Math.exp(-t / tau));
      }
    });
    y = filt(y, 'hp', fs, 4500, 0.7);
  } else if (name === 'shaker') {
    y = seg(0.085, (y, n) => {
      const z = filt(noise(n, 8), 'bp', fs, 7200, 0.9);
      for (let i = 0; i < n; i++) { const t = i / fs; y[i] = z[i] * 1.8 * sm(t / 0.011) * Math.exp(-Math.max(0, t - 0.011) / 0.026); }
    });
  } else if (name === 'tamb') {
    y = seg(0.17, (y, n) => {
      const z = filt(noise(n, 9), 'bp', fs, 8200, 0.7), r = rng(17), P = [];
      for (let k = 0; k < 9; k++) P.push([5200 + 7000 * (r() + 1) / 2, 0.5 + 0.5 * (r() + 1) / 2, 0.025 + 0.05 * (r() + 1) / 2]);
      for (let i = 0; i < n; i++) {
        const t = i / fs; let s = 0;
        for (const [f, a, tc] of P) s += a * Math.sin(TAU * f * t + 3 * Math.sin(TAU * 31 * t)) * Math.exp(-t / tc);
        y[i] = (s * 0.5 + z[i] * 1.4 * Math.exp(-t / 0.03)) * Math.min(1, t / 0.0004);
      }
    });
  } else if (name === 'ride') {
    y = seg(0.31, (y, n) => {
      const z = filt(noise(n, 12), 'bp', fs, 6000, 0.6);
      const P = [[2870, 1, 0.15], [4160, 0.8, 0.12], [5230, 0.7, 0.1], [6580, 0.55, 0.09], [7710, 0.4, 0.07]];
      for (let i = 0; i < n; i++) {
        const t = i / fs; let s = 0;
        for (const [f, a, tc] of P) s += a * Math.sin(TAU * f * t + 1.3 * Math.sin(TAU * f * 0.41 * t)) * Math.exp(-t / tc);
        y[i] = (s * 0.7 + z[i] * 0.9 * Math.exp(-t / 0.09)) * Math.min(1, t / 0.0005);
      }
    });
  } else if (name === 'riser') {
    y = seg(0.36, (y, n) => { const z = filt(filt(noise(n, 14), 'hp', fs, 1800), 'lp', fs, 9000); for (let i = 0; i < n; i++) y[i] = z[i]; });
  } else throw new Error('perc ' + name);
  let d = resample(y, fs, rate);
  fadeOut(d, name === 'riser' ? 0 : Math.max(8, Math.floor(d.length * 0.08)));
  norm(d);
  const n = d.length & ~1, data = new Int8Array(n + 4);
  for (let i = 0; i < n; i++) data[i] = Math.round(d[i] * 127);
  if (name === 'riser') {                       // looped noise: crossfade the join
    const L = n & ~1, x = 800;
    for (let i = 0; i < x; i++) { const w = i / x; data[i] = Math.round(data[i] * w + data[L - x + i] * (1 - w)); }
    return { data: data.subarray(0, L - x), loopStart: 0, loopLen: L - x };
  }
  return { data, loopStart: n, loopLen: 4 };
}
export function buildPaula(name, key) {
  const def = PAULA_DEFS.find(d => d.name === name);
  if (def.tone) {
    const N = Number(key.slice(name.length)), t = toneCycle(name, N, def.cycles);
    return { ...t, N, name: key };
  }
  return { ...percData(name, def.per), period: def.per, name: key };
}
