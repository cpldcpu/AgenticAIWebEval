"""Print a demo's debug block from LatentCap64 RAM dumps, and check that no frame was lost.

Block (little-endian words after the marker "DBG!"): frame counter, overruns, last raster line of the
work, then up to 13 free words. Usage: python tools/dbg.py <demo>/check/<name> f1 f2 ... [--strict]
--strict: fail on overruns, or when the counter and the emulator's frames advance differently.
"""
import struct
import sys

strict = "--strict" in sys.argv
prefix, *frames = [a for a in sys.argv[1:] if a != "--strict"]
last, bad = None, False
for f in map(int, frames):
    ram = open(f"{prefix}_d{f:05d}_ram.bin", "rb").read()
    at = [i for i in range(0x10000 - 36) if ram[i:i + 4] == b"DBG!" and struct.unpack_from("<H", ram, i + 4)[0]]
    if not at:
        print(f"frame {f}: no running DBG! block")
        bad = True
        continue
    w = struct.unpack_from("<16H", ram, at[0] + 4)
    note = ""
    if last:
        want, got = (f - last[0]) & 0xFFFF, (w[0] - last[1]) & 0xFFFF
        note = f"  +{got} in {want} frames" + ("" if want == got else "  <- FRAMES LOST")
        bad |= want != got
    bad |= w[1] != 0
    print(f"frame {f} (${at[0]:04X}): count {w[0]}, overruns {w[1]}, end line {w[2]}, free {list(w[3:])}{note}")
    last = (f, w[0])
raise SystemExit(int(strict and bad))
