// OFFSET: first and last song frame each bank sample can be read (conservative), from out/song.json + out/bank.json.
//   node lifetimes.mjs   writes out/lifetimes.json and prints the table (used to split the sample files and to plan slow RAM by lifetime)
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { ROWS, FRAMES, rowStartFrame } from './song.mjs';
import { bassFor } from './bank.mjs';
const here = dirname(fileURLToPath(import.meta.url));
const song = JSON.parse(readFileSync(join(here, 'out/song.json'), 'utf8'));
const bank = JSON.parse(readFileSync(join(here, 'out/bank.json'), 'utf8'));
const T = song.tracks;
const use = new Map();                                   // sample name -> { first, last } in rows
const touch = (n, r0, r1) => { const u = use.get(n); if (!u) use.set(n, { first: r0, last: r1 }); else { u.first = Math.min(u.first, r0); u.last = Math.max(u.last, r1); } };
const nextRow = (list, i) => (i + 1 < list.length ? list[i + 1].row : ROWS);       // a voice plays until its track's next event
for (const t of ['kick', 'snare', 'aux']) T[t].forEach((e, i) => { if (e.slot) touch(`${t}:${e.slot}`, e.row, e.row + 16); });
T.pad.forEach((e, i) => { if (e.pad) touch(`pad:${e.pad}`, e.row, Math.min(ROWS, nextRow(T.pad, i) + 8)); });
T.keys.forEach((e, i) => touch(`keys:${e.chord}`, e.row, e.row + 16));
for (const t of ['lead', 'top']) T[t].forEach((e, i) => { if (e.ins) touch(`paula:${e.ins}`, e.row, Math.min(ROWS, nextRow(T[t], i) + 3 + 16)); });
T.bass.forEach((e, i) => { if (e.note && e.note < 0xfe) touch(`bass:${bassFor(e.note)}`, e.row, Math.min(ROWS, nextRow(T.bass, i) + 16)); });
const out = bank.samples.map(s => {
  const u = use.get(s.name) ?? { first: s.firstRow, last: s.firstRow + 16 };
  return { name: s.name, file: s.file, off: s.offset, len: s.length, first: rowStartFrame(u.first), last: Math.min(FRAMES, rowStartFrame(Math.min(ROWS - 1, u.last))) };
});
writeFileSync(join(here, 'out/lifetimes.json'), JSON.stringify(out, null, 1));
for (const s of out) console.log(s.name.padEnd(20), s.file.padEnd(18), String(s.len).padStart(6), String(s.first).padStart(5), String(s.last).padStart(5));
