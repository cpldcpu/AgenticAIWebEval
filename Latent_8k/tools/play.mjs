// Plays a release from start to end like a viewer: loads the file, clicks, watches, waits for the start screen.
//   node tools/play.mjs <introDir | http address> [file=intro.html] [speed=1]
// Reports start-up time, frames, long gaps, captions, sound, graphics errors, network access and page errors.
// speed 6 runs the clocks six times faster: good for a quick check of the whole show, useless for the frame rate.
// SIZE=1440 picks a resolution: the link with that number, or #1440 in the address. SHOTS=<dir> takes pictures at 5 places
// (each one costs a few frames). Exits with 1 if something is wrong. An intro's own menu needs its own verify.mjs.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { launch } from './page.mjs';
const [, , where, file = 'intro.html', speed = 1] = process.argv, web = /^http/.test(where), { SIZE, SHOTS } = process.env;
const url = web ? where : pathToFileURL(path.join(path.resolve(where), file)).href;
const browser = await launch(['--mute-audio', '--autoplay-policy=no-user-gesture-required', '--window-size=1920,1080'], { defaultViewport: { width: 1920, height: 1080 } });
let wrong = [];
try {
  const page = await browser.newPage(); let loads = 0;
  page.on('load', () => loads++);
  page.on('pageerror', e => wrong.push('error: ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.location()?.url)) wrong.push('console: ' + m.text().slice(0, 300)); });
  page.on('request', r => { if (!web && !/^(file|data|blob|about):/.test(r.url())) wrong.push('network: ' + r.url()); });
  await page.evaluateOnNewDocument(speed => {
    const real = performance.now.bind(performance), raf = requestAnimationFrame.bind(window), warp = t => window.T0 ? T0 + (t - T0) * speed : t;
    window.show = { times: [], captions: [], glerrors: 0 };
    let drawn = 0;
    if (speed !== 1) {
      performance.now = () => warp(real());
      const clock = Object.getOwnPropertyDescriptor(BaseAudioContext.prototype, 'currentTime').get;
      Object.defineProperty(BaseAudioContext.prototype, 'currentTime', { get() { return clock.call(this) * (window.T0 ? speed : 1); } });
    }
    window.requestAnimationFrame = f => raf(t => { drawn = 0; f(warp(t)); if (drawn && window.T0) show.times.push(t); });
    const start = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (...a) {
      let peak = 0, bad = 0;
      for (let c = 0; c < this.buffer.numberOfChannels; c++) for (const v of this.buffer.getChannelData(c)) isFinite(v) ? peak = Math.max(peak, Math.abs(v)) : bad++;
      window.show = { times: [], captions: [], glerrors: 0, seconds: this.buffer.duration, rate: this.buffer.sampleRate, peak: +peak.toFixed(3), bad };
      window.T0 = real();
      return start.apply(this, a);
    };
    const gl = WebGL2RenderingContext.prototype;
    for (const k of ['drawArrays', 'drawArraysInstanced']) {
      const draw = gl[k];
      gl[k] = function (...a) {
        draw.apply(this, a);
        if (drawn || this.getParameter(this.FRAMEBUFFER_BINDING) !== null) return;
        drawn = 1;
        if (show.times.length % 60 === 0) {
          if (this.getError()) show.glerrors++;
          const text = document.body.innerText.replace(/\s+/g, ' ').trim();
          if (show.captions.at(-1) !== text) show.captions.push(text);
          show.size = this.canvas.width + 'x' + this.canvas.height;
        }
      };
    }
  }, +speed);
  const ready = () => page.waitForFunction(() => document.body && (document.querySelector('a') || /click/i.test(document.body.innerText)), { timeout: 180000 });
  const t0 = Date.now();
  await page.goto(url + (SIZE && !web ? '#' + SIZE : '')); await ready();
  console.log('start screen after', Date.now() - t0, 'ms');
  const links = await page.$$('a'), t1 = Date.now(), first = loads;
  if (links.length) {
    const names = await Promise.all(links.map(l => l.evaluate(e => e.id + ' ' + e.innerText))), i = names.findIndex(n => n.includes(SIZE || '1080'));
    await links[Math.max(0, i)].click();
  } else await page.mouse.click(960, 540);
  await page.waitForFunction(() => window.show.times.length > 5, { timeout: 180000 });
  const seconds = await page.evaluate(() => show.seconds);
  console.log('playing', Date.now() - t1, 'ms after the click;', seconds.toFixed(2), 's of sound');
  // the page may load itself again at the end, so keep the last state
  let state, marks = SHOTS ? [.05, .25, .5, .75, .95] : [];
  if (SHOTS) fs.mkdirSync(SHOTS, { recursive: true });
  const begin = Date.now(), limit = seconds / speed * 1e3 + 12000; let over = false;
  while (!over && Date.now() - begin < limit) {
    await new Promise(r => setTimeout(r, 500));
    const s = await page.evaluate(() => ({ ...show, idle: !!document.querySelector('a') || /click/i.test(document.body.innerText) })).catch(() => 0);
    const done = (Date.now() - begin) * speed / 1e3 / seconds;
    if (loads > first || (s && s.idle && done > .5)) over = true;
    if (s && s.times.length > 5) state = s;
    if (done > marks[0]) await page.screenshot({ path: path.join(SHOTS, `play_${marks.shift()}.png`) });
  }
  if (!over) console.log('note: no start screen after the end (many older intros stop on the last picture)');
  const T = state.times, d = T.slice(1).map((t, i) => t - T[i]), run = (T.at(-1) - T[0]) / 1e3;
  console.log(`${T.length} frames in ${run.toFixed(1)} s (${(d.length / run).toFixed(1)} per second) at ${state.size}; gaps over 20 ms: ${d.filter(x => x > 20).length}, over 34 ms: ${d.filter(x => x > 34).length}`);
  const long = d.map((x, i) => [x, (T[i] - T[0]) / 1e3]).filter(x => x[0] > 34).sort((a, b) => b[0] - a[0]).slice(0, 8);
  if (long.length) console.log('longest:', long.map(x => `${x[0].toFixed(0)} ms at ${x[1].toFixed(1)} s`).join(', '));
  console.log(`sound at ${state.rate} Hz, peak ${state.peak}, broken samples ${state.bad}`);
  console.log('text on screen:', JSON.stringify(state.captions));
  if (state.bad) wrong.push('broken samples');
  if (state.glerrors) wrong.push('graphics errors: ' + state.glerrors);
} finally { await browser.close(); }
console.log(wrong.length ? 'WRONG\n' + [...new Set(wrong)].join('\n') : 'OK');
process.exitCode = wrong.length ? 1 : 0;
