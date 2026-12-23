// The machines our productions are made for. The section names its own in section.json,
// a demo can name another in source/disk.json: { "machine": "a1200" }; without either: a500.
//   cpu    compiler and assembler option      aga   defines AGA, takes the A1200's Kickstart
//   cap    settings for LatentCap             uae   settings for WinUAE
// Both emulators only approximate the speed of a 68020 or 68030: see Latent_Amiga1200_trackmo/00_speed.
// LatentCap: CPU.OVERCLOCKING counts in 7.09 MHz (2 = 14.2, 7 = 49.7; without it an A1200 runs at 7 MHz). MOBO.MODEL gives the 32-bit bus;
// for 32-bit fast RAM it must be an A4000, because vAmiga puts that RAM on Zorro III only. The program sees the same addresses as with a card.
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

// Kickstart 3.0 or 3.1 of an A1200 (AMIGA_ROM_A1200); the names in D:/Emulators do not say so, the check sum does: 39.106
const rom1200 = () => {
  const f = process.env.AMIGA_ROM_A1200 ?? 'D:/Emulators/WinUAE/ROMs/Kick.rom';
  if (!existsSync(f)) throw new Error('no Kickstart for the A1200: set AMIGA_ROM_A1200');
  return f;
};
// MON.PALETTE=RGB: the default monitor model rounds in linear light and turns every channel below about 35 of 255 black
const aga = ['AGNUS.REVISION=AGA', 'DENISE.REVISION=AGA', 'MEM.CHIP_RAM=2048', 'MEM.SLOW_RAM=0', 'MON.PALETTE=RGB'];
const uaeAga = { chipset: 'aga', chipset_compatible: 'A1200', chipmem_size: '4', bogomem_size: '0', cpu_24bit_addressing: 'true' };
export const machines = {
  a500: { cpu: '-m68000', aga: false, cap: [], uae: {} },
  a1200: {
    cpu: '-m68020', aga: true, rom: rom1200, cap: [...aga, 'MOBO.MODEL=A1200', 'CPU.REVISION=68EC020', 'CPU.OVERCLOCKING=2'],
    uae: { ...uaeAga, cpu_type: '68ec020', cpu_model: '68020', cpu_speed: 'real', cpu_compatible: 'true', cpu_cycle_exact: 'true', cpu_memory_cycle_exact: 'true', blitter_cycle_exact: 'true' },
  },
  'a1200-030': {
    cpu: '-m68030', aga: true, rom: rom1200, cap: [...aga, 'CPU.REVISION=68030', 'MOBO.MODEL=A4000', 'MEM.Z3_RAM=16384', 'CPU.OVERCLOCKING=7'],
    uae: { ...uaeAga, cpu_type: '68030', cpu_model: '68030', cpu_speed: 'real', cpu_multiplier: '14', cpu_compatible: 'true', cpu_cycle_exact: 'true', cpu_memory_cycle_exact: 'true', blitter_cycle_exact: 'true', cpu_24bit_addressing: 'false', z3mem_size: '16' },
  },
};
const json = f => existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : {};
// section.json next to the productions: { "machine", "limit" (bytes of the packed program), "pack" (more Shrinkler options) }
export const sectionOf = dir => ({ limit: 40960, pack: [], ...json(join(dir, '..', 'section.json')) });
export function machineOf(dir) {
  const name = process.env.MACHINE ?? json(join(dir, 'source', 'disk.json')).machine ?? sectionOf(dir).machine ?? 'a500';
  if (!machines[name]) throw new Error(`unknown machine ${name}: ${Object.keys(machines).join(', ')}`);
  return { name, ...machines[name] };
}
