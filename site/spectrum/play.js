// Plays a prod's TAP on an emulated ZX Spectrum 128 in this page: jsspeccy-core.wasm is the core of JSSpeccy 3 by Matt Westcott
// (licence and source: license.md). Nothing comes from another site, and there is no Sinclair ROM: the few bytes of ROM below are our own.
// They hand the blocks of the tape to the prod's own loader, as fast as it asks for them.
// The sound card is the clock: frames are computed ahead of it, and each picture waits until its own sound is heard.
const $ = id => document.getElementById(id), body = document.body, { tap } = body.dataset;
const W = 320, H = 240, AHEAD = 0.12, FPS = 3546900 / 70908;             // AHEAD: seconds of sound kept ready
let core = null, ctx = null, node = null, file = null, run = 0;

const say = (t, bad) => { $('state').textContent = t; $('state').classList.toggle('bad', !!bad); };
// opened from disk, a page may not fetch; a local build has the same file as a script that calls local()
const held = {};
window.local = (name, b64) => held[name] = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
const fromScript = url => new Promise((ok, no) => {
  const s = document.createElement('script'), name = url.split('/').pop();
  s.src = url + '.js';
  s.onload = () => ok(held[name]);
  s.onerror = () => no(new Error(`${name}.js is missing, run node site/build.mjs`));
  document.head.append(s);
});
const bytes = async url => {
  if (location.protocol === 'file:') return fromScript(url);
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return new Uint8Array(await r.arrayBuffer());
};

// the sound thread: plays the blocks it is sent and reports how many samples have been heard
const WORKLET = `registerProcessor('ay', class extends AudioWorkletProcessor {
  constructor() { super(); this.q = []; this.at = 0; this.played = 0; this.n = 0; this.port.onmessage = e => this.q.push(e.data); }
  process(_, [out]) {
    const o = out[0];
    for (let i = 0; i < o.length && this.q.length; i++) {
      o[i] = this.q[0][this.at++]; this.played++;
      if (this.at === this.q[0].length) { this.q.shift(); this.at = 0; }
    }
    for (let c = 1; c < out.length; c++) out[c].set(o);
    if (++this.n % 4 === 0) this.port.postMessage(this.played);
    return true;
  }
});`;

const PALETTE = Array.from({ length: 16 }, (_, i) => { const v = i > 7 ? 255 : 215; return (255 << 24 | (i & 1 ? v : 0) << 16 | (i & 4 ? v : 0) << 8 | (i & 2 ? v : 0)) >>> 0; });

// puts the machine into the state in which the BASIC line of the tape has just started the loader; returns the blocks that the loader will ask for
function insert(tape) {
  const blocks = [], w = (b, i) => b[i] | b[i + 1] << 8;
  for (let p = 0; p + 2 < tape.length;) { const n = w(tape, p); blocks.push(tape.subarray(p + 2, p + 2 + n)); p += 2 + n; }
  const h = blocks.findIndex(b => b.length === 19 && b[0] === 0 && b[1] === 3);       // the header of the loader's machine code
  if (h < 0 || !blocks[h + 1]) throw new Error('not a tape of ours');
  const M = new Uint8Array(core.memory.buffer), at = core.MACHINE_MEMORY, start = w(blocks[h], 14), code = blocks[h + 1].subarray(1, -1);
  core.setMachineType(128); core.reset(); core.setTapeTraps(1);
  M.fill(0, at, at + 0x4000 * 10);
  for (const page of [8, 9]) {                                                       // our ROM: a return for the interrupt, and the door to the tape
    const rom = at + page * 0x4000;
    M.set([0xFB, 0xC9], rom + 0x38);                                                 // EI: RET
    M.set([0x08, 0xC3, 0x6B, 0x05], rom + 0x556);                                    // EX AF,AF': JP $056B, where the core stops and asks for a block
    M.set([0xC9], rom + 0x5E2);                                                      // RET
  }
  M.set(code, at + 5 * 0x4000 + (start - 0x4000));                                   // black screen, black border
  const r = new Uint16Array(core.memory.buffer, core.REGISTERS, 12);
  r.fill(0); r[10] = start - 1;                                                      // SP
  core.setPC(start); core.setIFF1(1); core.setIFF2(1); core.setIM(1); core.setHalted(false);
  core.writePort(0xFE, 0); core.writePort(0x7FFD, 0x10); core.setTStates(0);
  return blocks.slice(h + 2);
}
// the core stopped at the tape routine of the ROM: IX address, DE length, A' block type
function feed(blocks) {
  const r = new Uint16Array(core.memory.buffer, core.REGISTERS, 12), b = blocks.shift(), n = r[2];
  const good = b && b[0] === r[4] >> 8 && b.length === n + 2;
  if (good) for (let i = 0; i < n; i++) core.poke(r[8] + i & 0xFFFF, b[i + 1]);
  r[0] = good ? r[0] | 1 : r[0] & ~1;
  core.setPC(0x5E2);
}

async function start() {
  const me = ++run;
  $('start').disabled = true;
  let blocks;
  try {
    say('loading …');
    ctx ??= new AudioContext({ latencyHint: 'interactive' });
    ctx.resume();
    file ??= await bytes(tap);
    if (!core) {
      core = (await WebAssembly.instantiate(await bytes('../../spectrum/jsspeccy-core.wasm'), {})).instance.exports;
      await ctx.audioWorklet.addModule('data:text/javascript,' + encodeURIComponent(WORKLET));
    }
    if (me !== run) return;
    blocks = insert(file);
  } catch (e) { say(`could not start it (${e.message})`, true); $('start').disabled = false; return; }
  node?.disconnect();
  node = new AudioWorkletNode(ctx, 'ay', { numberOfInputs: 0, outputChannelCount: [2] });
  node.connect(ctx.destination);

  body.classList.add('on');
  say('');
  const g = $('tv').getContext('2d'), waiting = [], rate = ctx.sampleRate;
  let heard = 0, heardAt = performance.now(), made = 0, count = 0, stopped = false, clock = 0, last = heardAt, dc = 0;
  node.port.onmessage = e => { heard = e.data; heardAt = performance.now(); };
  const stats = window.zxstats = { frames: 0, shown: 0, dry: 0, ms: 0 };
  const frame = () => {                                                               // one frame: picture and sound
    const n = Math.round((count + 1) * rate / FPS) - Math.round(count * rate / FPS); count++;
    core.setAudioSamplesPerFrame(n);
    for (let s = core.runFrame(); s; s = core.resumeFrame()) { if (s !== 2) return null; feed(blocks); }
    // the second channel lies behind the first; the mean of both gives the three voices nearly the same level, as on a television set
    const a = new Float32Array(core.memory.buffer, core.AUDIO_BUFFER_LEFT, 2048), sound = new Float32Array(n);
    for (let i = 0; i < n; i++) { const v = a[i] + a[i + 1024]; dc += (v - dc) * 40 / rate; sound[i] = v - dc; }
    const F = new Uint8Array(core.memory.buffer, core.FRAME_BUFFER, 0x6600), pic = new Uint32Array(W * H);
    for (let p = 0, o = 0, y = 0; y < H; y++) for (let x = 0; x < W;) {
      if (y >= 24 && y < 216 && x >= 32 && x < 288) {
        const dots = F[p++], c = F[p++], swap = c & 128 && count >> 4 & 1, hi = c >> 3 & 8, ink = PALETTE[c & 7 | hi], paper = PALETTE[c >> 3 & 7 | hi];
        for (let i = 128; i; i >>= 1) pic[o++] = !(dots & i) === !swap ? paper : ink;
        x += 8;
      } else { pic[o++] = pic[o++] = PALETTE[F[p++] & 7]; x += 2; }
    }
    return { sound, pic: new ImageData(new Uint8ClampedArray(pic.buffer), W, H) };
  };
  const tick = () => {
    if (me !== run) return;
    requestAnimationFrame(tick);
    if (ctx.state !== 'running') return;
    // samples heard by now: runs with the computer's clock and follows the sound thread's reports slowly, so it does not jitter
    const t = performance.now(), told = heard + Math.min(t - heardAt, 50) / 1000 * rate;
    clock += (t - last) / 1000 * rate; last = t;
    clock += (told - clock) * (Math.abs(told - clock) > 0.05 * rate ? 1 : 0.03);
    const now = Math.min(made, clock);
    if (stats.frames > 20 && heard >= made) stats.dry++;
    for (let i = 0; i < 12 && !stopped && made - now < AHEAD * rate; i++) {
      const t0 = performance.now(), f = frame();
      if (!f) { stopped = true; say('the program has stopped', true); break; }
      waiting.push([made, f.pic]);
      node.port.postMessage(f.sound);
      made += f.sound.length; stats.frames++; stats.ms += performance.now() - t0;
    }
    let pic = null;
    const ear = now - (ctx.outputLatency || 0) * rate;
    while (waiting.length && waiting[0][0] <= ear) pic = waiting.shift()[1];
    if (pic) { g.putImageData(pic, 0, 0); stats.shown++; }
  };
  requestAnimationFrame(tick);
}

document.addEventListener('visibilitychange', () => ctx && (document.hidden ? ctx.suspend() : ctx.resume()));
// the keyboard: eight half rows of five keys. The arrow keys are the cursor keys, caps shift with 5 to 8
const KEYS = {};
[' ZXCV', 'ASDFG', 'QWERT', '12345', '09876', 'POIUY', ' LKJH', '  MNB'].forEach((row, r) => [...row].forEach((k, i) => { if (k !== ' ') KEYS[k] = [[r, 1 << i]]; }));
Object.assign(KEYS, { Shift: [[0, 1]], Enter: [[6, 1]], ' ': [[7, 1]], Control: [[7, 2]] });
[['ArrowLeft', '5'], ['ArrowDown', '6'], ['ArrowUp', '7'], ['ArrowRight', '8']].forEach(([a, k]) => KEYS[a] = [[0, 1], ...KEYS[k]]);
for (const type of ['keydown', 'keyup']) addEventListener(type, e => {
  const k = KEYS[e.key.length === 1 ? e.key.toUpperCase() : e.key];
  if (!k || e.metaKey || !body.classList.contains('on') || e.target.closest?.('button, a')) return;
  e.preventDefault();
  for (const [row, mask] of k) type === 'keydown' ? core.keyDown(row, mask) : core.keyUp(row, mask);
});
$('start').onclick = start;
$('again').onclick = e => { e.target.blur(); start(); };
$('full').onclick = e => { e.target.blur(); document.fullscreenElement ? document.exitFullscreen() : $('screen').requestFullscreen(); };
