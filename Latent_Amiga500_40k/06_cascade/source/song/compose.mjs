// Generates src/song.h: 72 bars @ 150 BPM (5 frames/row, 16 rows/bar = 115.20 s) in F# minor.
// Ch0=Drums(L), Ch1=Bass(R), Ch2=Chords/Arp(R), Ch3=Glass/Lead/Pluck(L)
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));

const I = {
  NONE: 0, KICK: 1, SNARE: 2, HATC: 3, HATO: 4,
  BASS: 5, GLASS: 6, LEAD: 7, PLUCK: 8,
  CHORD_FSM: 9, CHORD_D: 10, CHORD_A: 11, CHORD_E: 12, CHORD_BM: 13, CHORD_CSM: 14,
  OFF: 255
};

const FX = { NONE: 0, ARP: 1, SLIDE: 2, VIB: 3 };

// BASS note table (64-step period vs 128-samp wave, base 212 = C-3): A1=9, C2=12, D2=14, E2=16, Fs2=18..
const BN = {
  A1:9, B1:11, Cs2:13, D2:14, E2:16, Fs2:18, Gs2:20,
  A2:21, B2:23, Cs3:25, D3:26, E3:28, Fs3:30
};

// GLASS / LEAD / PLUCK note table (32-samp wave, base 424 = C-4): 12=C3, 24=C4, 36=C5
const MN = {
  Fs3:18, A3:21, B3:23, Cs4:25, D4:26, E4:28, Fs4:30, Gs4:32,
  A4:33, B4:35, Cs5:37, D5:38, E5:40, Fs5:42, Gs5:44, A5:45
};

function makeBar() {
  return Array.from({ length: 16 }, () => [
    { inst: 0, note: 0, vol: 0, decay: 0, fx: 0, param: 0 },
    { inst: 0, note: 0, vol: 0, decay: 0, fx: 0, param: 0 },
    { inst: 0, note: 0, vol: 0, decay: 0, fx: 0, param: 0 },
    { inst: 0, note: 0, vol: 0, decay: 0, fx: 0, param: 0 },
  ]);
}
const ev = (inst, note = 24, vol = 56, decay = 0, fx = 0, param = 0) => ({ inst, note, vol, decay, fx, param });

function addDrums(bar, style) {
  for (let r = 0; r < 16; r++) {
    if (style === 'pulse') {
      if (r === 0 || r === 8) bar[r][0] = ev(I.KICK, 24, 54, 0);
      else if (r === 4 || r === 12) bar[r][0] = ev(I.HATO, 24, 24, 2);
      else if ((r & 1) === 0) bar[r][0] = ev(I.HATC, 24, 20, 0);
    } else if (style === 'brk' || style === 'brk_fill') {
      if (r === 0 || r === 10) bar[r][0] = ev(I.KICK, 24, 62, 0);
      else if (r === 4 || r === 12) bar[r][0] = ev(I.SNARE, 24, 58, 0);
      else if (r === 2 || r === 6 || r === 14) bar[r][0] = ev(I.HATO, 24, 34, 0);
      else bar[r][0] = ev(I.HATC, 24, 24, 0);
      if (style === 'brk_fill' && r >= 13) bar[r][0] = ev(r === 15 ? I.KICK : I.SNARE, 24, 46 + (r - 13) * 8, 0);
    } else if (style === 'drive' || style === 'drive_fill') {
      if (r === 0 || r === 6 || r === 10) bar[r][0] = ev(I.KICK, 24, 64, 0);
      else if (r === 4 || r === 12) bar[r][0] = ev(I.SNARE, 24, 62, 0);
      else if (r === 8) bar[r][0] = ev(I.KICK, 24, 54, 0);
      else if ((r & 3) === 2) bar[r][0] = ev(I.HATO, 24, 38, 0);
      else bar[r][0] = ev(I.HATC, 24, 26, 0);
      if (style === 'drive_fill' && r >= 13) bar[r][0] = ev(I.SNARE, 24, 52 + (r - 13) * 6, 0);
    } else if (style === 'half') {
      if (r === 0) bar[r][0] = ev(I.KICK, 24, 56, 0);
      else if (r === 8) bar[r][0] = ev(I.SNARE, 24, 48, 3);
      else if (r === 4 || r === 12) bar[r][0] = ev(I.HATO, 24, 28, 3);
      else if ((r & 1) === 0) bar[r][0] = ev(I.HATC, 24, 18, 0);
    }
  }
}

function addBass(bar, root, fifth, style) {
  const oct = root + 12;
  if (style === 'pedal') {
    bar[0][1] = ev(I.BASS, root, 44, 1);
    bar[8][1] = ev(I.BASS, root, 40, 2);
  } else if (style === 'slide') {
    const seq = [root, 0, root, oct, 0, fifth, oct, 0, root, 0, oct, root, 0, fifth, oct, fifth];
    for (let r = 0; r < 16; r++) {
      if (!seq[r]) continue;
      const isSlide = (r === 3 || r === 11 || r === 15);
      bar[r][1] = ev(I.BASS, seq[r], r % 4 === 0 ? 50 : 42, 6, isSlide ? FX.SLIDE : 0, isSlide ? 12 : 0);
    }
  } else if (style === 'pump') {
    for (let r = 0; r < 16; r += 2) {
      const n = (r === 6 || r === 14) ? oct : root;
      bar[r][1] = ev(I.BASS, n, r % 4 === 0 ? 50 : 40, 6);
    }
  }
}

function addChords(bar, chordInst, arpNote, arpParam, mode) {
  if (mode === 'pad') {
    bar[0][2] = ev(chordInst, 24, 30, 0);
  } else if (mode === 'stab_arp') {
    bar[0][2] = ev(chordInst, 24, 32, 1);
    bar[6][2] = ev(I.PLUCK, arpNote, 36, 3, FX.ARP, arpParam);
    bar[12][2] = ev(I.PLUCK, arpNote, 34, 4, FX.ARP, arpParam);
  } else if (mode === '0xy_arp') {
    bar[0][2] = ev(chordInst, 24, 34, 2);
    bar[4][2] = ev(I.PLUCK, arpNote, 38, 2, FX.ARP, arpParam);
    bar[10][2] = ev(I.PLUCK, arpNote + 12 > 45 ? arpNote : arpNote + 12, 36, 3, FX.ARP, arpParam);
  }
}

function addLead(bar, instId, notes, vol = 60, decay = 2, fx = 0, param = 0) {
  for (let r = 0; r < 16; r++) {
    if (!notes[r]) continue;
    const item = Array.isArray(notes[r])
      ? ev(instId, notes[r][0], vol, decay, notes[r][1] ?? fx, notes[r][2] ?? param)
      : ev(instId, notes[r], vol, decay, fx, param);
    bar[r][3] = item;
  }
}

const patterns = [];
const pushBar = b => (patterns.push(b), patterns.length - 1);

// ---- Part 1: Cataract (Bars 0..13) ----
const P_CAT_FSM = (() => { const b = makeBar(); addDrums(b,'pulse'); addBass(b,BN.Fs2,BN.Cs2,'pedal'); addChords(b,I.CHORD_FSM,MN.Fs4,0x37,'pad'); addLead(b,I.GLASS,[MN.Fs4,0,0,MN.A4,0,0,MN.Cs5,0,MN.B4,0,0,MN.A4,0,0,MN.Gs4,0],58,2); return pushBar(b); })();
const P_CAT_D   = (() => { const b = makeBar(); addDrums(b,'pulse'); addBass(b,BN.D2,BN.A1,'pedal');   addChords(b,I.CHORD_D,MN.D4,0x47,'pad');    addLead(b,I.GLASS,[MN.Fs4,0,0,MN.A4,0,0,MN.D5,0,MN.Cs5,0,0,MN.A4,0,0,MN.Fs4,0],58,2); return pushBar(b); })();
const P_CAT_A   = (() => { const b = makeBar(); addDrums(b,'pulse'); addBass(b,BN.A1,BN.E2,'pedal');   addChords(b,I.CHORD_A,MN.A4,0x47,'pad');    addLead(b,I.GLASS,[MN.E4,0,0,MN.A4,0,0,MN.Cs5,0,MN.E5,0,0,MN.Cs5,0,0,MN.B4,0],60,2); return pushBar(b); })();
const P_CAT_E   = (() => { const b = makeBar(); addDrums(b,'brk_fill'); addBass(b,BN.E2,BN.B1,'pedal');addChords(b,I.CHORD_E,MN.E4,0x47,'pad');    addLead(b,I.GLASS,[MN.Gs4,0,0,MN.B4,0,0,MN.E5,0,MN.B4,0,0,MN.Gs4,0,0,MN.E4,0],60,2); return pushBar(b); })();

// ---- Part 2: Conduit (Bars 14..27) ----
const P_CND_FSM = (() => { const b = makeBar(); addDrums(b,'brk'); addBass(b,BN.Fs2,BN.Cs2,'slide'); addChords(b,I.CHORD_FSM,MN.Fs4,0x37,'stab_arp'); addLead(b,I.GLASS,[MN.Cs5,0,0,MN.Fs5,0,0,MN.E5,0,MN.Cs5,0,MN.B4,0,MN.A4,0,MN.Gs4,0],62,2); return pushBar(b); })();
const P_CND_D   = (() => { const b = makeBar(); addDrums(b,'brk'); addBass(b,BN.D2,BN.A1,'slide');   addChords(b,I.CHORD_D,MN.D4,0x47,'stab_arp');   addLead(b,I.GLASS,[MN.D5,0,0,MN.Fs5,0,0,MN.A5,0,MN.Fs5,0,MN.E5,0,MN.D5,0,MN.Cs5,0],62,2); return pushBar(b); })();
const P_CND_A   = (() => { const b = makeBar(); addDrums(b,'brk'); addBass(b,BN.A1,BN.E2,'slide');   addChords(b,I.CHORD_A,MN.A3,0x47,'stab_arp');   addLead(b,I.GLASS,[MN.E5,0,0,MN.Cs5,0,0,MN.A4,0,MN.B4,0,MN.Cs5,0,MN.E5,0,MN.Fs5,0],62,2); return pushBar(b); })();
const P_CND_CSM = (() => { const b = makeBar(); addDrums(b,'brk_fill'); addBass(b,BN.Cs2,BN.Gs2,'slide'); addChords(b,I.CHORD_CSM,MN.Cs4,0x37,'stab_arp'); addLead(b,I.GLASS,[MN.Gs5,0,0,MN.E5,0,0,MN.Cs5,0,MN.B4,0,MN.Cs5,0,MN.E5,0,MN.Gs5,0],62,2); return pushBar(b); })();

// ---- Part 3: Swarm (Bars 28..41) ----
const P_SWM_FSM = (() => { const b = makeBar(); addDrums(b,'brk'); addBass(b,BN.Fs2,BN.Cs2,'pump'); addChords(b,I.CHORD_FSM,MN.Fs4,0x37,'0xy_arp'); addLead(b,I.LEAD,[MN.Fs5,0,0,0,[MN.E5,FX.SLIDE,6],0,MN.Cs5,0,MN.A4,0,0,0,MN.B4,0,MN.Cs5,0],58,2,FX.VIB,4); return pushBar(b); })();
const P_SWM_D   = (() => { const b = makeBar(); addDrums(b,'brk'); addBass(b,BN.D2,BN.A1,'pump');   addChords(b,I.CHORD_D,MN.D4,0x47,'0xy_arp');   addLead(b,I.LEAD,[MN.D5,0,0,0,[MN.Fs5,FX.SLIDE,6],0,MN.A5,0,MN.Fs5,0,0,0,MN.E5,0,MN.D5,0],58,2,FX.VIB,4); return pushBar(b); })();
const P_SWM_E   = (() => { const b = makeBar(); addDrums(b,'brk'); addBass(b,BN.E2,BN.B1,'pump');   addChords(b,I.CHORD_E,MN.E4,0x47,'0xy_arp');   addLead(b,I.LEAD,[MN.E5,0,0,0,[MN.Gs5,FX.SLIDE,6],0,MN.B4,0,MN.E5,0,0,0,MN.Cs5,0,MN.B4,0],58,2,FX.VIB,4); return pushBar(b); })();
const P_SWM_BM  = (() => { const b = makeBar(); addDrums(b,'brk_fill'); addBass(b,BN.B1,BN.Fs2,'pump'); addChords(b,I.CHORD_BM,MN.B3,0x37,'0xy_arp'); addLead(b,I.GLASS,[MN.B4,0,MN.D5,0,MN.Fs5,0,MN.D5,0,MN.Cs5,0,MN.B4,0,MN.A4,0,MN.Gs4,0],62,2); return pushBar(b); })();

// ---- Part 4: Kefrens Turbine Climax (Bars 42..55) ----
const P_KEF_FSM = (() => { const b = makeBar(); addDrums(b,'drive'); addBass(b,BN.Fs2,BN.Cs2,'slide'); addChords(b,I.CHORD_FSM,MN.Fs4,0x37,'0xy_arp'); addLead(b,I.LEAD,[MN.Fs5,0,MN.A5,0,[MN.Gs5,FX.SLIDE,8],0,MN.Fs5,0,MN.Cs5,0,MN.E5,0,[MN.Fs5,FX.SLIDE,8],0,MN.A5,0],62,2); return pushBar(b); })();
const P_KEF_D   = (() => { const b = makeBar(); addDrums(b,'drive'); addBass(b,BN.D2,BN.A1,'slide');   addChords(b,I.CHORD_D,MN.D4,0x47,'0xy_arp');   addLead(b,I.LEAD,[MN.D5,0,MN.Fs5,0,[MN.A5,FX.SLIDE,8],0,MN.Fs5,0,MN.E5,0,MN.D5,0,MN.Cs5,0,MN.A4,0],62,2); return pushBar(b); })();
const P_KEF_A   = (() => { const b = makeBar(); addDrums(b,'drive'); addBass(b,BN.A1,BN.E2,'slide');   addChords(b,I.CHORD_A,MN.A3,0x47,'0xy_arp');   addLead(b,I.LEAD,[MN.A5,0,MN.E5,0,[MN.Cs5,FX.SLIDE,8],0,MN.E5,0,MN.Fs5,0,MN.E5,0,MN.Cs5,0,MN.B4,0],62,2); return pushBar(b); })();
const P_KEF_CSM = (() => { const b = makeBar(); addDrums(b,'drive_fill'); addBass(b,BN.Cs2,BN.Gs2,'slide'); addChords(b,I.CHORD_CSM,MN.Cs4,0x37,'0xy_arp'); addLead(b,I.GLASS,[MN.Gs5,0,MN.E5,0,MN.Cs5,0,MN.E5,0,MN.Gs5,0,MN.Fs5,0,MN.E5,0,MN.Cs5,0],64,2); return pushBar(b); })();

// ---- Part 5: Sluice Nocturne & Outro (Bars 56..71) ----
const P_SLU_FSM = (() => { const b = makeBar(); addDrums(b,'half'); addBass(b,BN.Fs2,BN.Cs2,'pedal'); addChords(b,I.CHORD_FSM,MN.Fs4,0x37,'pad'); addLead(b,I.GLASS,[MN.Cs5,0,0,0,MN.Fs5,0,0,0,MN.E5,0,0,0,MN.Cs5,0,MN.A4,0],60,2,FX.VIB,4); return pushBar(b); })();
const P_SLU_D   = (() => { const b = makeBar(); addDrums(b,'half'); addBass(b,BN.D2,BN.A1,'pedal');   addChords(b,I.CHORD_D,MN.D4,0x47,'pad');   addLead(b,I.GLASS,[MN.A4,0,0,0,MN.D5,0,0,0,MN.Fs5,0,0,0,MN.E5,0,MN.D5,0],60,2,FX.VIB,4); return pushBar(b); })();
const P_SLU_E   = (() => { const b = makeBar(); addDrums(b,'half'); addBass(b,BN.E2,BN.B1,'pedal');   addChords(b,I.CHORD_E,MN.E4,0x47,'pad');   addLead(b,I.GLASS,[MN.B4,0,0,0,MN.E5,0,0,0,MN.Gs5,0,0,0,MN.Fs5,0,MN.E5,0],60,2,FX.VIB,4); return pushBar(b); })();
const P_SLU_A   = (() => { const b = makeBar(); addDrums(b,'pulse'); addBass(b,BN.A1,BN.E2,'pedal');  addChords(b,I.CHORD_A,MN.A4,0x47,'pad');   addLead(b,I.GLASS,[MN.A4,0,0,MN.Cs5,0,0,MN.E5,0,MN.A5,0,0,MN.E5,0,0,MN.Cs5,0],58,2); return pushBar(b); })();
const P_SLU_END = (() => { const b = makeBar(); addBass(b,BN.Fs2,BN.Cs2,'pedal'); addChords(b,I.CHORD_FSM,MN.Fs4,0x37,'pad'); addLead(b,I.GLASS,[MN.Fs5,0,0,0,0,0,0,0,MN.Cs5,0,0,0,0,0,0,0],56,1,FX.VIB,5); return pushBar(b); })();

// 72 bars @ 1.60 s/bar = 115.20 s:
//  0..13 (14): Part 1 Cataract
// 14..27 (14): Part 2 Conduit
// 28..41 (14): Part 3 Swarm
// 42..55 (14): Part 4 Kefrens Turbine
// 56..71 (16): Part 5 Sluice + Outro
const order = [
  // 0..13
  P_CAT_FSM, P_CAT_D, P_CAT_A, P_CAT_E,
  P_CAT_FSM, P_CAT_D, P_CAT_A, P_CAT_E,
  P_CAT_FSM, P_CAT_D, P_CND_FSM, P_CND_D, P_CND_A, P_CND_CSM,
  // 14..27
  P_CND_FSM, P_CND_D, P_CND_A, P_CND_CSM,
  P_CND_FSM, P_CND_D, P_CND_A, P_CND_CSM,
  P_CND_FSM, P_CND_D, P_CND_A, P_CND_CSM, P_CND_FSM, P_CND_CSM,
  // 28..41
  P_SWM_FSM, P_SWM_D, P_SWM_E, P_SWM_BM,
  P_SWM_FSM, P_SWM_D, P_SWM_E, P_SWM_BM,
  P_SWM_FSM, P_SWM_D, P_SWM_E, P_SWM_BM, P_SWM_FSM, P_SWM_BM,
  // 42..55
  P_KEF_FSM, P_KEF_D, P_KEF_A, P_KEF_CSM,
  P_KEF_FSM, P_KEF_D, P_KEF_A, P_KEF_CSM,
  P_KEF_FSM, P_KEF_D, P_KEF_A, P_KEF_CSM, P_KEF_FSM, P_KEF_CSM,
  // 56..71
  P_SLU_FSM, P_SLU_D, P_SLU_E, P_SLU_A,
  P_SLU_FSM, P_SLU_D, P_SLU_E, P_SLU_A,
  P_SLU_FSM, P_SLU_D, P_CAT_A, P_CAT_E,
  P_SLU_A, P_SLU_D, P_SLU_FSM, P_SLU_END,
];

let out = `// Generated by song/compose.mjs — 72 bars @ 150 BPM (5 frames/row, 16 rows/bar = 115.20 s)
#pragma once
#include "hw.h"

#define SONG_LEN ${order.length}
#define NPATTERNS ${patterns.length}

typedef struct {
    u8 inst;
    u8 note;
    u8 vol;
    u8 decay;
    u8 fx;
    u8 param;
} SongEvent;

static const u8 song_order[SONG_LEN] = {
    ${order.join(', ')}
};

static const SongEvent song_patterns[NPATTERNS][64] = {
`;

for (let pi = 0; pi < patterns.length; pi++) {
  out += `  {\n`;
  for (let r = 0; r < 16; r++) {
    const row = patterns[pi][r].map(e => `{${e.inst},${e.note},${e.vol},${e.decay},${e.fx},${e.param}}`).join(',');
    out += `    ${row},\n`;
  }
  out += `  },\n`;
}
out += `};\n`;

const outPath = join(here, '..', 'src', 'song.h');
writeFileSync(outPath, out, 'utf8');
console.log(`wrote ${outPath} (${patterns.length} patterns, ${order.length} bars)`);
