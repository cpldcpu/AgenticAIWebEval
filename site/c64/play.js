// Plays a prod's PRG in vc64web (https://vc64web.github.io), the browser version of VirtualC64 by Dirk W. Hoffmann and
// mithrendal. Nothing is loaded from there before the visitor clicks. The emulator runs in a frame on its own site; we
// send it the file as a message, so the file needs no cross-origin access. Counterpart of ../amiga/play.js.
const EMU = 'https://vc64web.github.io';
const $ = id => document.getElementById(id), body = document.body, { prg } = body.dataset;
let frame = null, sent = false, poll = 0, late = 0, asked = 0, file = null;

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

async function start() {
  say('fetching the file …');
  $('start').disabled = true;
  try { file ??= await bytes(prg); }
  catch (e) { say(`could not load it (${e.message})`, true); $('start').disabled = false; return; }
  sent = false; asked = 0;
  frame?.remove();
  frame = document.createElement('iframe');
  frame.allow = 'autoplay; fullscreen; gamepad';
  frame.title = 'C64 emulator';
  // no dialog_on_disk: false here: vc64web then expects a script to do the loading and does not type RUN
  frame.src = `${EMU}/#${encodeURIComponent(JSON.stringify({
    openROMS: true, dialog_on_missing_roms: false, navbar: false, wide: false, border: 1,
    port2: true, touch: matchMedia('(pointer: coarse)').matches,        // joystick: arrow keys and space, on a phone the screen
  }))}`;
  $('screen').append(frame);
  body.classList.add('on');
  say('starting the emulator …');
  clearInterval(poll);
  frame.onload = () => { sent = false; clearInterval(poll); poll = setInterval(ask, 500); ask(); };
  clearTimeout(late);
  late = setTimeout(() => { if (!sent) say('the emulator does not answer; is vc64web.github.io blocked?', true); }, 40000);
}
const post = m => frame.contentWindow.postMessage(m, EMU);
const ask = () => post('poll_state');

addEventListener('message', e => {
  if (!frame || e.source !== frame.contentWindow || e.origin !== EMU) return;
  if (e.data?.msg === 'render_run_state' && e.data.value && !sent) {       // the machine runs: hand over the file, it types RUN itself
    sent = true;
    post({ cmd: 'load', file_name: prg, file });
    say('loading, a few seconds');
    setTimeout(() => say(''), 8000);
    frame.focus();                                                       // so that the keys reach the emulator
  }
  if (e.data?.msg === 'render_current_audio_state' && sent) {
    if (e.data.value === 'running') clearInterval(poll);
    else if (++asked === 8) say('no sound yet? click the picture');
  }
});

$('start').onclick = start;
$('again').onclick = start;
$('full').onclick = () => document.fullscreenElement ? document.exitFullscreen() : $('screen').requestFullscreen();
