// Plays a prod's disk in vAmigaWeb (https://vamigaweb.github.io), the emulator by Dirk W. Hoffmann and mithrendal.
// Nothing is loaded from there before the visitor clicks. The emulator runs in a frame on its own site. We send it
// the machine settings, a Kickstart and the disk, all through messages, so the files need no cross-origin access.
const EMU = 'https://vamigaweb.github.io';
const $ = id => document.getElementById(id), body = document.body, { adf, disk, machine } = body.dataset;
let ownRom = null, frame = null, sent = false, poll = 0, late = 0, asked = 0, note = '';

// a stock A500, a stock A1200, or an A1200 with a 68030 at 50 MHz and 16 MB (vAmiga puts that memory on Zorro III, so the board is an A4000);
// the settings a visitor may have stored in vAmigaWeb are overridden, not changed
const fast = machine === 'a1200-030', aga = fast || machine === 'a1200';
const SETUP = (fast ? ['AGNUS_REVISION=AGA', 'DENISE_REVISION=AGA', 'CHIP_RAM=2048', 'SLOW_RAM=0', 'FAST_RAM=0', 'MOBO_MODEL=A4000', 'Z3_RAM=16384',
  'CPU_REVISION=5', 'CPU_OVERCLOCKING=7'] // 5: 68030
  : aga ? ['AGNUS_REVISION=AGA', 'DENISE_REVISION=AGA', 'CHIP_RAM=2048', 'SLOW_RAM=0', 'FAST_RAM=2048', 'Z3_RAM=0', 'MOBO_MODEL=A1200',
    'CPU_REVISION=2', 'CPU_OVERCLOCKING=2'] // 2: 68EC020, at twice 7 MHz; the fast RAM is for AROS, which leaves too little of 2 MB
  : ['AGNUS_REVISION=OCS', 'DENISE_REVISION=OCS', 'CHIP_RAM=512', 'SLOW_RAM=512', 'FAST_RAM=0',
    'CPU_REVISION=0', 'CPU_OVERCLOCKING=0', 'MOBO_MODEL=A500']).join('\\n');

const say = (t, bad) => { $('state').textContent = t; $('state').classList.toggle('bad', !!bad); };
// opened from disk, a page may not fetch; a local build has the same files as scripts that call local()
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
const base64 = b => {
  let s = '';
  for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768));
  return btoa(s);
};
let files = null;

async function start() {
  say('fetching the disk …');
  $('start').disabled = true;
  try { files = { disk: base64(await bytes(adf)), rom: ownRom || !aga && await bytes('../../amiga/kickslopstart.rom') }; }
  catch (e) { say(`could not load it (${e.message})`, true); $('start').disabled = false; return; }
  sent = false;
  frame?.remove();
  frame = document.createElement('iframe');
  frame.allow = 'autoplay; fullscreen; gamepad';
  frame.title = 'Amiga emulator';
  frame.src = `${EMU}/#${encodeURIComponent(JSON.stringify({
    AROS: !files.rom, wait_for_kickstart_injection: !!files.rom, // the A1200 starts with the free AROS ROM that vAmigaWeb brings along
    dialog_on_missing_roms: false, dialog_on_disk: false,
    navbar: false, touch: false, wide: false, border: 0.3,
  }))}`;
  $('screen').append(frame);
  body.classList.add('on');
  say('starting the emulator …');
  clearInterval(poll);
  // ask for its state until it answers. On a first visit it reloads itself once, so every load starts over.
  frame.onload = () => { sent = false; clearInterval(poll); poll = setInterval(ask, 500); ask(); };
  clearTimeout(late);
  late = setTimeout(() => { if (!sent) say('the emulator does not answer; is vamigaweb.github.io blocked?', true); }, 40000);
}
const post = m => frame.contentWindow.postMessage(m, EMU);
const ask = () => post('poll_state');

addEventListener('message', e => {
  if (!frame || e.source !== frame.contentWindow || e.origin !== EMU) return;
  if (e.data?.msg === 'render_run_state' && !sent) {
    sent = true;
    post({ cmd: 'script', script: `wasm_configure_multi("${SETUP}")` });
    if (aga) post({ cmd: 'script', script: 'wasm_set_color_palette("directRGB")' }); // the simulated monitor turns dark tones black
    if (files.rom) post({ cmd: 'load', kickstart_rom: files.rom });
    // its own load command would open a dialog that asks for the drive, so the disk goes into DF0 by script
    post({ cmd: 'script', script: `wasm_loadfile(${JSON.stringify(disk)}, Uint8Array.from(atob("${files.disk}"), c => c.charCodeAt(0)), 0);
      if (!is_running()) app.button_run_click();` });
    // it connects its sound output on a click inside its frame; the click on our page counts too, so do it now
    post({ cmd: 'script', script: 'await connect_audio_processor(); remove_unlock_user_action();' });
    say(note = ownRom ? 'booting from disk' : 'booting from disk, up to 30 seconds');
    asked = 0;
    setTimeout(() => { note = ''; say(''); }, 30000);
  }
  // the click on our page normally allows sound; if the browser still holds it back, say how to get it
  if (e.data?.msg === 'render_current_audio_state' && sent) {
    if (e.data.value === 'running') { say(note); clearInterval(poll); }
    else if (++asked === 8) say('no sound yet? click the picture');
  }
});

$('start').onclick = start;
$('again').onclick = start;
$('full').onclick = () => document.fullscreenElement ? document.exitFullscreen() : $('screen').requestFullscreen();
$('rom').onchange = async () => {
  const f = $('rom').files[0];
  if (!f) return;
  const b = new Uint8Array(await f.arrayBuffer());
  if (b.length !== 262144 && b.length !== 524288) { ownRom = null; say('that is not a 256 or 512 KB Kickstart file', true); return; }
  ownRom = b;
  say(`uses ${f.name}; the file stays on your computer`);
};
