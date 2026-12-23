// Open an intro's ADF in WinUAE (the build bundled with amiga-debug) as a stock A500, for a check by eye
// against the LatentCap captures. Usage: node tools/winuae.mjs <intro-dir> [--release] [--print]
//   --release  boot <dir>/<name>.adf instead of <dir>/build/<name>.adf
//   --print    print the command line instead of starting WinUAE
// Machine: 68000, OCS, PAL, 512 KB chip + 512 KB slow RAM, no fast RAM, Kickstart 1.3 (AMIGA_ROM),
// or the machine named in source/disk.json (machines.mjs: a1200, a1200-030, with their Kickstart 3.0).
// DF0 only, no GUI. WinUAE's own window and keys apply (F12 opens its settings).
import { spawn } from 'node:child_process';
import { existsSync, readdirSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';
import os from 'node:os';
import { machineOf } from './machines.mjs';

const args = process.argv.slice(2);
const dir = resolve(args.find(a => !a.startsWith('--')) ?? '.');
const name = basename(dir).replace(/^\d+_/, '');
const adf = args.includes('--release') ? join(dir, `${name}.adf`) : join(dir, 'build', `${name}.adf`);
if (!existsSync(adf)) throw new Error(`missing ${adf}`);
const machine = machineOf(dir);
const rom = machine.aga ? machine.rom() : process.env.AMIGA_ROM ?? 'D:/Emulators/WinUAE/ROMs/KICK13.ROM';
if (!existsSync(rom)) throw new Error(`Kickstart ROM not found at ${rom} (set AMIGA_ROM)`);

const ext = join(os.homedir(), '.vscode', 'extensions');
const found = readdirSync(ext).filter(d => d.startsWith('bartmanabyss.amiga-debug-')).sort().pop();
if (!found) throw new Error('VS Code extension bartmanabyss.amiga-debug is not installed');
const exe = join(process.env.AMIGA_BIN ?? join(ext, found, 'bin', 'win32'), 'winuae-gdb.exe');

const set = {
  use_gui: 'no', cpu_type: '68000', cpu_speed: 'real', cpu_compatible: 'true', cycle_exact: 'true',
  chipset: 'ocs', ntsc: 'false', chipmem_size: '1', bogomem_size: '2', fastmem_size: '0',
  kickstart_rom_file: rom, floppy0: adf, nr_floppies: '1', floppy0type: '0',
  sound_output: 'exact', sound_stereo_separation: '7',
  ...machine.uae,
};
const argv = Object.entries(set).flatMap(([k, v]) => ['-s', `${k}=${v}`]);
if (args.includes('--print')) console.log([exe, ...argv].map(a => (/\s/.test(a) ? `"${a}"` : a)).join(' '));
else {
  spawn(exe, argv, { detached: true, stdio: 'ignore' }).unref();
  console.log(`WinUAE started with ${adf}`);
}
