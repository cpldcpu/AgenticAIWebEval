// Generates src/song.h: 64 bars @ 125 BPM (6 frames/row, 16 rows/bar = 122.88 s)
// 4 channels: Ch0=Drums(L), Ch1=Bass(R), Ch2=Chords/Arps(R), Ch3=Harp/Bell Lead(L)
import { writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));

const I = {
  NONE: 0, KICK: 1, SNARE: 2, HATC: 3, HATO: 4,
  BASS: 5, HARP: 6, BELL: 7, ARP: 8,
  CHORD_DM: 9, CHORD_BB: 10, CHORD_F: 11, CHORD_C: 12, CHORD_AM: 13, CHORD_DMAJ: 14,
  OFF: 255
};

// Note indices matching player.c note_mul_q12[48]
// For BASS (64-samp): C2=12, D2=14, E2=16, F2=17, G2=19, A2=21, Bb2=22, C3=24, D3=26...
// For HARP/BELL/ARP (32-samp): C3=12 .. C4=24 .. C5=36 .. A5=45
const N = {
  C2:12, D2:14, E2:16, F2:17, G2:19, A2:21, Bb2:22,
  C3:24, Cs3:25, D3:26, E3:28, F3:29, Fs3:30, G3:31, A3:33, Bb3:34,
  C4:24, D4:26, E4:28, F4:29, Fs4:30, G4:31, A4:33, Bb4:34,
  C5:36, D5:38, E5:40, F5:41, Fs5:42, G5:43, A5:45
};

// Override bass octaves cleanly via explicit helper
const BN = {
  A1:9, Bb1:10,
  C2:12, D2:14, E2:16, F2:17, G2:19, A2:21, Bb2:22,
  C3:24, D3:26, E3:28, F3:29, G3:31, A3:33, Bb3:34
};
const MN = {
  D3:14, E3:16, F3:17, G3:19, A3:21, Bb3:22,
  C4:24, D4:26, E4:28, F4:29, Fs4:30, G4:31, A4:33, Bb4:34,
  C5:36, D5:38, E5:40, F5:41, Fs5:42, G5:43, A5:45
};

function makeBar() {
  return Array.from({ length: 16 }, () => [
    { inst: 0, note: 0, vol: 0, decay: 0, vib: 0 },
    { inst: 0, note: 0, vol: 0, decay: 0, vib: 0 },
    { inst: 0, note: 0, vol: 0, decay: 0, vib: 0 },
    { inst: 0, note: 0, vol: 0, decay: 0, vib: 0 },
  ]);
}
const ev = (inst, note = 24, vol = 56, decay = 0, vib = 0) => ({ inst, note, vol, decay, vib });

function addDrums(bar, style) {
  for (let r = 0; r < 16; r++) {
    if (style === 'soft') {
      if (r === 0 || r === 8) bar[r][0] = ev(I.KICK, 24, 52, 0, 0);
      else if (r === 4 || r === 12) bar[r][0] = ev(I.HATC, 24, 26, 0, 0);
      else if ((r & 1) === 1 && r > 8) bar[r][0] = ev(I.HATC, 24, 18, 0, 0);
    } else if (style === 'groove' || style === 'fill') {
      if (r === 0 || r === 6 || r === 8 || r === 10) bar[r][0] = ev(I.KICK, 24, 62, 0, 0);
      else if (r === 4 || r === 12) bar[r][0] = ev(I.SNARE, 24, 56, 0, 0);
      else if (r === 2 || r === 14) bar[r][0] = ev(I.HATO, 24, 36, 0, 0);
      else bar[r][0] = ev(I.HATC, 24, 26, 0, 0);
      if (style === 'fill' && (r === 13 || r === 14 || r === 15)) {
        bar[r][0] = ev(I.SNARE, 24, 42 + (r - 13) * 10, 0, 0);
      }
    } else if (style === 'drive' || style === 'drive_fill') {
      if (r === 0 || r === 4 || r === 8 || r === 12) {
        bar[r][0] = ev(r === 4 || r === 12 ? I.SNARE : I.KICK, 24, 64, 0, 0);
      } else if (r === 6 || r === 10) {
        bar[r][0] = ev(I.KICK, 24, 56, 0, 0);
      } else if ((r & 3) === 2) {
        bar[r][0] = ev(I.HATO, 24, 38, 0, 0);
      } else {
        bar[r][0] = ev(I.HATC, 24, 28, 0, 0);
      }
      if (style === 'drive_fill' && r >= 13) {
        bar[r][0] = ev(r === 15 ? I.KICK : I.SNARE, 24, 58, 0, 0);
      }
    } else if (style === 'halftime') {
      if (r === 0) bar[r][0] = ev(I.KICK, 24, 56, 0, 0);
      else if (r === 8) bar[r][0] = ev(I.SNARE, 24, 48, 3, 0);
      else if (r === 4 || r === 12) bar[r][0] = ev(I.HATO, 24, 28, 3, 0);
      else if ((r & 1) === 0) bar[r][0] = ev(I.HATC, 24, 20, 0, 0);
    }
  }
}

function addBass(bar, root, style) {
  const oct = root + 12;
  if (style === 'pedal') {
    bar[0][1] = ev(I.BASS, root, 44, 1, 0);
    bar[8][1] = ev(I.BASS, root, 38, 2, 0);
  } else if (style === 'pulse') {
    for (let r = 0; r < 16; r += 2) {
      const n = (r === 6 || r === 14) ? oct : root;
      const v = (r % 4 === 0) ? 48 : 38;
      bar[r][1] = ev(I.BASS, n, v, 5, 0);
    }
  } else if (style === 'bounce') {
    const seq = [root, 0, oct, root, 0, root, oct, 0, root, 0, oct, root, 0, oct, root, oct];
    for (let r = 0; r < 16; r++) {
      if (seq[r]) bar[r][1] = ev(I.BASS, seq[r], r % 4 === 0 ? 50 : 42, 6, 0);
    }
  }
}

function addChordAndArp(bar, chordInst, arpNotes, mode) {
  if (mode === 'pad') {
    bar[0][2] = ev(chordInst, 24, 30, 0, 0);
  } else if (mode === 'stab_arp') {
    bar[0][2] = ev(chordInst, 24, 32, 1, 0);
    for (let r = 4; r < 16; r += 2) {
      bar[r][2] = ev(I.ARP, arpNotes[(r >> 1) % arpNotes.length], 34, 6, 0);
    }
  } else if (mode === 'full_arp') {
    bar[0][2] = ev(chordInst, 24, 34, 1, 0);
    for (let r = 3; r < 16; r++) {
      if (r === 8) bar[r][2] = ev(chordInst, 24, 28, 1, 0);
      else bar[r][2] = ev(I.ARP, arpNotes[r % arpNotes.length], (r & 1) ? 28 : 36, 6, 0);
    }
  }
}

function addLead(bar, instId, notes, vol = 60, decay = 2, vib = 0) {
  for (let r = 0; r < 16; r++) {
    if (notes[r]) bar[r][3] = ev(instId, notes[r], vol, decay, vib);
  }
}

const patterns = [];
function pushBar(b) { patterns.push(b); return patterns.length - 1; }

// ---- Intro / Lighthouse patterns (0..3) ----
const P_INTRO_DM = (() => { const b = makeBar(); addChordAndArp(b, I.CHORD_DM, [], 'pad'); addBass(b, BN.D2, 'pedal'); addLead(b, I.HARP, [MN.D4,0,0,MN.F4,0,0,MN.A4,0,MN.G4,0,0,MN.F4,0,0,MN.E4,0], 58, 2, 0); return pushBar(b); })();
const P_INTRO_BB = (() => { const b = makeBar(); addChordAndArp(b, I.CHORD_BB, [], 'pad'); addBass(b, BN.Bb1, 'pedal'); addLead(b, I.HARP, [MN.D4,0,0,MN.F4,0,0,MN.Bb4,0,MN.A4,0,0,MN.G4,0,0,MN.F4,0], 58, 2, 0); return pushBar(b); })();
const P_INTRO_F  = (() => { const b = makeBar(); addDrums(b, 'soft'); addChordAndArp(b, I.CHORD_F, [], 'pad'); addBass(b, BN.F2, 'pedal'); addLead(b, I.HARP, [MN.C4,0,0,MN.F4,0,0,MN.A4,0,MN.C5,0,0,MN.A4,0,0,MN.G4,0], 60, 2, 0); return pushBar(b); })();
const P_INTRO_C  = (() => { const b = makeBar(); addDrums(b, 'soft'); addChordAndArp(b, I.CHORD_C, [], 'pad'); addBass(b, BN.C2, 'pedal'); addLead(b, I.HARP, [MN.E4,0,0,MN.G4,0,0,MN.C5,0,MN.G4,0,0,MN.E4,0,0,MN.D4,0], 60, 2, 0); return pushBar(b); })();

// ---- Astrolabe groove patterns (4..7) ----
const P_GRV_DM = (() => { const b = makeBar(); addDrums(b, 'groove'); addBass(b, BN.D2, 'bounce'); addChordAndArp(b, I.CHORD_DM, [MN.D4,MN.F4,MN.A4,MN.D5], 'stab_arp'); addLead(b, I.HARP, [MN.A4,0,0,MN.D5,0,0,MN.F5,0,MN.E5,0,MN.D5,0,MN.C5,0,MN.A4,0], 62, 2, 0); return pushBar(b); })();
const P_GRV_BB = (() => { const b = makeBar(); addDrums(b, 'groove'); addBass(b, BN.Bb1, 'bounce'); addChordAndArp(b, I.CHORD_BB, [MN.D4,MN.F4,MN.Bb4,MN.D5], 'stab_arp'); addLead(b, I.HARP, [MN.Bb4,0,0,MN.D5,0,0,MN.F5,0,MN.D5,0,MN.C5,0,MN.Bb4,0,MN.A4,0], 62, 2, 0); return pushBar(b); })();
const P_GRV_F  = (() => { const b = makeBar(); addDrums(b, 'groove'); addBass(b, BN.F2, 'bounce'); addChordAndArp(b, I.CHORD_F, [MN.C4,MN.F4,MN.A4,MN.C5], 'stab_arp'); addLead(b, I.HARP, [MN.C5,0,0,MN.A4,0,0,MN.F4,0,MN.G4,0,MN.A4,0,MN.C5,0,MN.D5,0], 62, 2, 0); return pushBar(b); })();
const P_GRV_AM = (() => { const b = makeBar(); addDrums(b, 'fill'); addBass(b, BN.A1, 'bounce'); addChordAndArp(b, I.CHORD_AM, [MN.E4,MN.A4,MN.C5,MN.E5], 'stab_arp'); addLead(b, I.HARP, [MN.E5,0,0,MN.C5,0,0,MN.A4,0,MN.G4,0,MN.E4,0,MN.G4,0,MN.A4,0], 62, 2, 0); return pushBar(b); })();

// ---- Archipelago major lift patterns (8..11) ----
const P_ARC_F  = (() => { const b = makeBar(); addDrums(b, 'groove'); addBass(b, BN.F2, 'pulse'); addChordAndArp(b, I.CHORD_F, [MN.F4,MN.A4,MN.C5,MN.F5], 'full_arp'); addLead(b, I.BELL, [MN.F5,0,0,0,MN.E5,0,MN.C5,0,MN.A4,0,0,0,MN.C5,0,MN.D5,0], 58, 2, 4); return pushBar(b); })();
const P_ARC_C  = (() => { const b = makeBar(); addDrums(b, 'groove'); addBass(b, BN.C2, 'pulse'); addChordAndArp(b, I.CHORD_C, [MN.E4,MN.G4,MN.C5,MN.E5], 'full_arp'); addLead(b, I.BELL, [MN.E5,0,0,0,MN.D5,0,MN.C5,0,MN.G4,0,0,0,MN.A4,0,MN.C5,0], 58, 2, 4); return pushBar(b); })();
const P_ARC_DM = (() => { const b = makeBar(); addDrums(b, 'groove'); addBass(b, BN.D2, 'pulse'); addChordAndArp(b, I.CHORD_DM, [MN.D4,MN.F4,MN.A4,MN.D5], 'full_arp'); addLead(b, I.HARP, [MN.D5,0,MN.F5,0,MN.A5,0,MN.G5,0,MN.F5,0,MN.E5,0,MN.D5,0,MN.C5,0], 62, 2, 0); return pushBar(b); })();
const P_ARC_BB = (() => { const b = makeBar(); addDrums(b, 'fill'); addBass(b, BN.Bb1, 'pulse'); addChordAndArp(b, I.CHORD_BB, [MN.D4,MN.F4,MN.Bb4,MN.D5], 'full_arp'); addLead(b, I.HARP, [MN.Bb4,0,MN.D5,0,MN.F5,0,MN.D5,0,MN.C5,0,MN.Bb4,0,MN.A4,0,MN.G4,0], 62, 2, 0); return pushBar(b); })();

// ---- Solar Corona climax patterns (12..15) ----
const P_CLX_DM = (() => { const b = makeBar(); addDrums(b, 'drive'); addBass(b, BN.D2, 'bounce'); addChordAndArp(b, I.CHORD_DM, [MN.D4,MN.A4,MN.D5,MN.F5], 'full_arp'); addLead(b, I.HARP, [MN.D5,0,MN.F5,0,MN.A5,0,0,MN.G5,MN.F5,0,MN.E5,0,MN.D5,0,MN.F5,0], 64, 2, 0); return pushBar(b); })();
const P_CLX_BB = (() => { const b = makeBar(); addDrums(b, 'drive'); addBass(b, BN.Bb1, 'bounce'); addChordAndArp(b, I.CHORD_BB, [MN.Bb3,MN.F4,MN.Bb4,MN.D5], 'full_arp'); addLead(b, I.BELL, [MN.F5,0,MN.D5,0,MN.Bb4,0,0,MN.D5,MN.F5,0,MN.G5,0,MN.F5,0,MN.D5,0], 60, 2, 0); return pushBar(b); })();
const P_CLX_C  = (() => { const b = makeBar(); addDrums(b, 'drive'); addBass(b, BN.C2, 'bounce'); addChordAndArp(b, I.CHORD_C, [MN.C4,MN.G4,MN.C5,MN.E5], 'full_arp'); addLead(b, I.HARP, [MN.E5,0,MN.G5,0,MN.E5,0,0,MN.C5,MN.D5,0,MN.E5,0,MN.G5,0,MN.E5,0], 64, 2, 0); return pushBar(b); })();
const P_CLX_AM = (() => { const b = makeBar(); addDrums(b, 'drive_fill'); addBass(b, BN.A1, 'bounce'); addChordAndArp(b, I.CHORD_AM, [MN.A3,MN.E4,MN.A4,MN.C5], 'full_arp'); addLead(b, I.BELL, [MN.A5,0,MN.E5,0,MN.C5,0,MN.E5,0,MN.G5,0,MN.E5,0,MN.D5,0,MN.C5,0], 60, 2, 0); return pushBar(b); })();

// ---- Nocturne Observatory EHB patterns (16..19) ----
const P_NOC_DM = (() => { const b = makeBar(); addDrums(b, 'halftime'); addBass(b, BN.D2, 'pedal'); addChordAndArp(b, I.CHORD_DM, [], 'pad'); addLead(b, I.BELL, [MN.A4,0,0,0,MN.D5,0,0,0,MN.F5,0,0,0,MN.E5,0,MN.D5,0], 60, 2, 5); return pushBar(b); })();
const P_NOC_BB = (() => { const b = makeBar(); addDrums(b, 'halftime'); addBass(b, BN.Bb1, 'pedal'); addChordAndArp(b, I.CHORD_BB, [], 'pad'); addLead(b, I.BELL, [MN.F4,0,0,0,MN.Bb4,0,0,0,MN.D5,0,0,0,MN.C5,0,MN.Bb4,0], 60, 2, 5); return pushBar(b); })();
const P_NOC_AM = (() => { const b = makeBar(); addDrums(b, 'halftime'); addBass(b, BN.A1, 'pedal'); addChordAndArp(b, I.CHORD_AM, [], 'pad'); addLead(b, I.BELL, [MN.E4,0,0,0,MN.A4,0,0,0,MN.C5,0,0,0,MN.G4,0,MN.E4,0], 60, 2, 5); return pushBar(b); })();
const P_NOC_F  = (() => { const b = makeBar(); addDrums(b, 'halftime'); addBass(b, BN.F2, 'pedal'); addChordAndArp(b, I.CHORD_F, [], 'pad'); addLead(b, I.HARP, [MN.C5,0,0,MN.A4,0,0,MN.F4,0,MN.G4,0,0,MN.A4,0,0,MN.C5,0], 58, 2, 0); return pushBar(b); })();

// ---- Dawn / First Light Credits patterns (20..21) ----
const P_DWN_DMAJ = (() => { const b = makeBar(); addDrums(b, 'soft'); addBass(b, BN.D2, 'pedal'); addChordAndArp(b, I.CHORD_DMAJ, [], 'pad'); addLead(b, I.HARP, [MN.D4,0,0,MN.Fs4,0,0,MN.A4,0,MN.D5,0,0,MN.A4,0,0,MN.Fs4,0], 58, 2, 0); return pushBar(b); })();
const P_DWN_END  = (() => { const b = makeBar(); addBass(b, BN.D2, 'pedal'); addChordAndArp(b, I.CHORD_DMAJ, [], 'pad'); addLead(b, I.BELL, [MN.D5,0,0,0,0,0,0,0,MN.A4,0,0,0,0,0,0,0], 54, 1, 5); return pushBar(b); })();

// 64 bars total:
// Bars  0..9  (10): Part 1 Lighthouse
// Bars 10..21 (12): Part 2 Astrolabe
// Bars 22..33 (12): Part 3 Archipelago
// Bars 34..45 (12): Part 4 Solar Corona
// Bars 46..55 (10): Part 5 Observatory
// Bars 56..63  (8): Part 6 Dawn Credits
const order = [
  // 0..9
  P_INTRO_DM, P_INTRO_BB, P_INTRO_F, P_INTRO_C,
  P_INTRO_DM, P_INTRO_BB, P_INTRO_F, P_INTRO_C,
  P_GRV_DM, P_GRV_AM,
  // 10..21
  P_GRV_DM, P_GRV_BB, P_GRV_F, P_GRV_AM,
  P_GRV_DM, P_GRV_BB, P_GRV_F, P_GRV_AM,
  P_GRV_DM, P_GRV_BB, P_GRV_F, P_GRV_AM,
  // 22..33
  P_ARC_F, P_ARC_C, P_ARC_DM, P_ARC_BB,
  P_ARC_F, P_ARC_C, P_ARC_DM, P_ARC_BB,
  P_ARC_F, P_ARC_C, P_ARC_DM, P_ARC_BB,
  // 34..45
  P_CLX_DM, P_CLX_BB, P_CLX_C, P_CLX_AM,
  P_CLX_DM, P_CLX_BB, P_CLX_C, P_CLX_AM,
  P_CLX_DM, P_CLX_BB, P_CLX_C, P_CLX_AM,
  // 46..55
  P_NOC_DM, P_NOC_BB, P_NOC_AM, P_NOC_F,
  P_NOC_DM, P_NOC_BB, P_NOC_AM, P_NOC_F,
  P_NOC_DM, P_NOC_BB,
  // 56..63
  P_ARC_F, P_ARC_C, P_DWN_DMAJ, P_DWN_DMAJ,
  P_INTRO_F, P_INTRO_C, P_DWN_DMAJ, P_DWN_END,
];

let out = `// Generated by song/compose.mjs — 64 bars @ 125 BPM (6 frames/row, 16 rows/bar = 122.88 s)
#pragma once
#include "hw.h"

#define SONG_LEN ${order.length}
#define NPATTERNS ${patterns.length}

typedef struct {
    u8 inst;
    u8 note;
    u8 vol;
    u8 decay;
    u8 vib;
    u8 pad;
} SongEvent;

static const u8 song_order[SONG_LEN] = {
    ${order.join(', ')}
};

static const SongEvent song_patterns[NPATTERNS][64] = {
`;

for (let pi = 0; pi < patterns.length; pi++) {
  out += `  {\n`;
  for (let r = 0; r < 16; r++) {
    const row = patterns[pi][r].map(e => `{${e.inst},${e.note},${e.vol},${e.decay},${e.vib},0}`).join(',');
    out += `    ${row},\n`;
  }
  out += `  },\n`;
}
out += `};\n`;

const outPath = join(here, '..', 'src', 'song.h');
writeFileSync(outPath, out, 'utf8');
console.log(`wrote ${outPath} (${patterns.length} patterns, ${order.length} bars)`);
