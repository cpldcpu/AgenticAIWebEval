// Plays a prod's PRG on an emulated Atari 520ST in this page: stemu.js is Hatari's cycle-exact core, compiled to WebAssembly
// (source: Latent_AtariST_onefile/tools/emu; licence: license.md). Nothing comes from another site. The TOS is EmuTOS, a free replacement.
// The sound card is the clock: frames are computed ahead of it, and each picture waits until its own sound is heard.
const $ = id => document.getElementById(id), body = document.body, { prg } = body.dataset;
const W = 416, H = 276, AHEAD = 0.12;                                   // the picture with its borders; seconds of sound kept ready
let emu = null, ctx = null, node = null, file = null, tos = null, run = 0;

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
const WORKLET = `registerProcessor('ym', class extends AudioWorkletProcessor {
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

async function start() {
  const me = ++run;
  $('start').disabled = true;
  try {
    say('loading …');
    ctx ??= new AudioContext({ latencyHint: 'interactive' });
    ctx.resume();
    file ??= await bytes(prg);
    tos ??= await bytes('../../atarist/etos192uk.img');
    if (!emu) {
      emu = await STEmu();
      await ctx.audioWorklet.addModule('data:text/javascript,' + encodeURIComponent(WORKLET));
    }
  } catch (e) { say(`could not start it (${e.message})`, true); $('start').disabled = false; return; }
  if (me !== run) return;
  node?.disconnect();
  node = new AudioWorkletNode(ctx, 'ym', { numberOfInputs: 0, outputChannelCount: [2] });
  node.connect(ctx.destination);
  const put = b => { const p = emu._malloc(b.length); emu.HEAPU8.set(b, p); return p; }, pt = put(tos), pp = put(file);
  const wrong = emu._web_start(pt, tos.length, pp, file.length, ctx.sampleRate); emu._free(pt); emu._free(pp);
  if (wrong) { say(emu.UTF8ToString(wrong), true); $('start').disabled = false; return; }
  // the start of the TOS is computed without being shown; it takes 85 frames
  const code = new DataView(file.buffer, file.byteOffset).getUint32(2);
  for (let i = 0; i < 1000 && !emu._web_running(code); i++) { emu._web_frame(); if (i % 25 === 24) await new Promise(r => setTimeout(r)); }
  if (me !== run) return;

  body.classList.add('on');
  say('');
  const g = $('tv').getContext('2d'), waiting = [];
  let heard = 0, heardAt = performance.now(), made = 0, stopped = false, clock = 0, last = heardAt;
  node.port.onmessage = e => { heard = e.data; heardAt = performance.now(); };
  const stats = window.ststats = { frames: 0, shown: 0, dry: 0, ms: 0 };
  const tick = () => {
    if (me !== run) return;
    requestAnimationFrame(tick);
    if (ctx.state !== 'running') return;
    // samples heard by now: runs with the computer's clock and follows the sound thread's reports slowly, so it does not jitter
    const t = performance.now(), told = heard + Math.min(t - heardAt, 50) / 1000 * ctx.sampleRate;
    clock += (t - last) / 1000 * ctx.sampleRate; last = t;
    clock += (told - clock) * (Math.abs(told - clock) > 0.05 * ctx.sampleRate ? 1 : 0.03);
    const now = Math.min(made, clock);
    if (stats.frames > 20 && heard >= made) stats.dry++;
    for (let i = 0; i < 12 && !stopped && made - now < AHEAD * ctx.sampleRate; i++) {
      const t0 = performance.now(), n = emu._web_frame();
      if (!emu._web_running(code)) { stopped = true; say('the program has ended'); break; }
      const a = emu._web_audio(), v = emu._web_pixels(), w = emu._web_width(), h = emu._web_height();
      waiting.push([made, new ImageData(new Uint8ClampedArray(emu.HEAPU8.slice(v, v + w * h * 4)), w, h)]);
      node.port.postMessage(emu.HEAPF32.slice(a >> 2, (a >> 2) + n));
      made += n; stats.frames++; stats.ms += performance.now() - t0;
    }
    let pic = null;
    const ear = now - (ctx.outputLatency || 0) * ctx.sampleRate;
    while (waiting.length && waiting[0][0] <= ear) pic = waiting.shift()[1];
    if (pic) {
      if (g.canvas.width !== pic.width || g.canvas.height !== pic.height) { g.canvas.width = pic.width; g.canvas.height = pic.height; }
      g.putImageData(pic, 0, 0); stats.shown++;
    }
  };
  requestAnimationFrame(tick);
}

document.addEventListener('visibilitychange', () => ctx && (document.hidden ? ctx.suspend() : ctx.resume()));
// the keys that demos use, as the ST's own scan codes
const KEYS = { ' ': 0x39, Enter: 0x1C, Escape: 0x01, ArrowUp: 0x48, ArrowDown: 0x50, ArrowLeft: 0x4B, ArrowRight: 0x4D };
'qwertyuiop'.split('').forEach((c, i) => KEYS[c] = 0x10 + i); 'asdfghjkl'.split('').forEach((c, i) => KEYS[c] = 0x1E + i);
'zxcvbnm'.split('').forEach((c, i) => KEYS[c] = 0x2C + i); '1234567890'.split('').forEach((c, i) => KEYS[c] = 0x02 + i);
for (const [type, down] of [['keydown', 1], ['keyup', 0]]) addEventListener(type, e => {
  const k = KEYS[e.key.length === 1 ? e.key.toLowerCase() : e.key];
  if (!k || e.repeat || e.ctrlKey || e.metaKey || e.altKey || !body.classList.contains('on') || e.target.closest?.('button, a')) return;
  e.preventDefault(); emu._web_key(k, down);
});
$('start').onclick = start;
$('again').onclick = e => { e.target.blur(); start(); };
$('full').onclick = e => { e.target.blur(); document.fullscreenElement ? document.exitFullscreen() : $('screen').requestFullscreen(); };
