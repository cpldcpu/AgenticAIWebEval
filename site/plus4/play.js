// Plays a prod's PRG on an emulated Commodore Plus/4 in this page: p4emu.js is the TED core of plus4emu by Istvan Varga,
// compiled to WebAssembly (source: Latent_Plus4_onefile/tools/emu; licence: license.md). Nothing comes from another site.
// The sound card is the clock: frames are computed ahead of it, and each picture waits until its own sound is heard.
const $ = id => document.getElementById(id), body = document.body, { prg } = body.dataset;
const W = 384, H = 288, AHEAD = 0.12;                                   // seconds of sound kept ready
let emu = null, ctx = null, node = null, file = null, run = 0;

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
const WORKLET = `registerProcessor('ted', class extends AudioWorkletProcessor {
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
    if (!emu) {
      emu = await P4Emu();
      await ctx.audioWorklet.addModule('data:text/javascript,' + encodeURIComponent(WORKLET));
    }
  } catch (e) { say(`could not start it (${e.message})`, true); $('start').disabled = false; return; }
  if (me !== run) return;
  node?.disconnect();
  node = new AudioWorkletNode(ctx, 'ted', { numberOfInputs: 0, outputChannelCount: [2] });
  node.connect(ctx.destination);
  emu._p4_new(ctx.sampleRate);
  const p = emu._malloc(file.length); emu.HEAPU8.set(file, p);
  const wrong = emu._p4_start(p, file.length); emu._free(p);
  if (wrong) { say(emu.UTF8ToString(wrong), true); $('start').disabled = false; return; }

  body.classList.add('on');
  say('');
  const g = $('tv').getContext('2d'), waiting = [];
  let heard = 0, heardAt = performance.now(), made = 0, stopped = false, clock = 0, last = heardAt;
  node.port.onmessage = e => { heard = e.data; heardAt = performance.now(); };
  const stats = window.p4stats = { frames: 0, shown: 0, dry: 0, ms: 0 };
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
      const t0 = performance.now(), n = emu._p4_frame();
      if (n < 0) { stopped = true; say('the program has stopped', true); break; }
      const a = emu._p4_audio(), v = emu._p4_pixels();
      waiting.push([made, new ImageData(new Uint8ClampedArray(emu.HEAPU8.slice(v, v + W * H * 4)), W, H)]);
      node.port.postMessage(emu.HEAPF32.slice(a >> 2, (a >> 2) + n));
      made += n; stats.frames++; stats.ms += performance.now() - t0;
    }
    let pic = null;
    const ear = now - (ctx.outputLatency || 0) * ctx.sampleRate;
    while (waiting.length && waiting[0][0] <= ear) pic = waiting.shift()[1];
    if (pic) { g.putImageData(pic, 0, 0); stats.shown++; }
  };
  requestAnimationFrame(tick);
}

document.addEventListener('visibilitychange', () => ctx && (document.hidden ? ctx.suspend() : ctx.resume()));
// joystick 1 on the arrow keys and the space bar; the space bar is also the machine's own
const KEYS = { ArrowUp: [80], ArrowDown: [81], ArrowLeft: [82], ArrowRight: [83], ' ': [86, 60], Enter: [1] };
for (const [type, down] of [['keydown', 1], ['keyup', 0]]) addEventListener(type, e => {
  if (!KEYS[e.key] || !body.classList.contains('on') || e.target.closest?.('button, a')) return;
  e.preventDefault();
  for (const k of KEYS[e.key]) emu._p4_key(k, down);
});
$('start').onclick = start;
$('again').onclick = e => { e.target.blur(); start(); };
$('full').onclick = e => { e.target.blur(); document.fullscreenElement ? document.exitFullscreen() : $('screen').requestFullscreen(); };
