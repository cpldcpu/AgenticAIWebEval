// Open a demo in VICE (x64sc), to check it by eye in a second, independent emulator.
// Usage: node tools/vice.mjs <demo-dir> [--release] [--old]     --old: 6569 and 6581 instead of 8565 and 8580
//        node tools/vice.mjs <demo-dir> --shot SECONDS          no window needed: picture after so many seconds -> check/vice.png
// Env: VICE = path of x64sc (default: found on the PATH)
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, rmSync } from 'node:fs';
import { join, basename, resolve } from 'node:path';
const args = process.argv.slice(2), at = args.indexOf('--shot'), dir = resolve(args.find((a, i) => !a.startsWith('--') && !(at >= 0 && i === at + 1)) ?? '.');
const name = basename(dir).replace(/^\d+_/, ''), prg = join(dir, args.includes('--release') ? '.' : 'build', `${name}.prg`), exe = process.env.VICE ?? 'x64sc';
if (!existsSync(prg)) throw new Error(`missing ${prg}`);
const a = ['-default', '-model', args.includes('--old') ? 'c64' : 'c64c', '-autostartprgmode', '1'], png = join(dir, 'check', 'vice.png');
if (at >= 0) { mkdirSync(join(dir, 'check'), { recursive: true }); rmSync(png, { force: true }); a.push('-warp', '+sound', '-limitcycles', String(Math.round(Number(args[at + 1]) * 985248)), '-exitscreenshot', png); }
const r = spawnSync(exe, [...a, '-autostart', prg], { stdio: at >= 0 ? 'ignore' : 'inherit' });
if (r.error) throw new Error(`cannot start ${exe}: set VICE to the path of x64sc`);
if (at >= 0) { if (!existsSync(png)) { console.error('VICE wrote no picture'); process.exit(1); } console.log(png); }   // VICE ends with status 1 at the cycle limit: that is normal
