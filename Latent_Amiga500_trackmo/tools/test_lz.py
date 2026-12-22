"""Boot a tiny OCS disk and compare the actual 68000 decoder's output to the input."""
import json
import os
from pathlib import Path
import subprocess

from lzmain import encode

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "tools/check/lztest"
CAP = ROOT.parent / "Latent_Amiga500_40k/tools/capture.mjs"


def main():
    # Each four-byte window contains the marker and a unique base-254 pair.
    literal = b"".join(bytes((255, n // 254, n % 254)) for n in range(21847))
    cases = [
        b"", b"last literals", b"abcdabcd", b"abcabcabcabc", b"abababab!",
        b"x" * 275, literal, b"z" * 65537, b"w" * 262150,
    ]
    src = DEMO / "source/src"
    src.mkdir(parents=True, exist_ok=True)
    (src.parent / "probe.bin").write_bytes(b"probe")
    (src.parent / "disk.json").write_text(json.dumps({
        "main_pack": "lz", "files": [{"name": "probe", "path": "probe.bin", "pack": False}]
    }))
    (src / "lzdec.asm").write_text('        include "lz_unpack.i"\n')
    vectors, calls = [], []
    expected = bytearray(b"LZok")
    for i, raw in enumerate(cases):
        packed = encode(raw)
        # If a trailing match reads another token, it copies the poison literal.
        data = packed + b"\x10\xee"
        vectors.append(f"static const u8 in{i}[]={{" + ",".join(map(str, data)) + "};")
        calls.append(f"    test(in{i}, {len(packed)}, {len(raw)});")
        expected.extend(raw + b"\xa5")
    (src / "main.c").write_text("""
#include "loader.h"
volatile u16 frame_count;
void vbl_interrupt(void) { frame_count++; }
u8 *lz_unpack(const u8 *, u32, u8 *);
static u8 *out;
static void test(const u8 *in, u32 bytes, u32 n) {
    out[n] = 0xa5;
    if (lz_unpack(in, bytes, out) != out+n || out[n] != 0xa5)
        for (;;) CUST(COLOR(0)) = 0xf00;
    out += n+1;
}
""" + "\n".join(vectors) + """
int main(void) {
    if (load_count()!=2 || load_size(1)!=5 || load_staging_size()!=4) for (;;) {}
    u8 *base = sys_alloc(""" + str(len(expected)+4) + """, MEMF_CHIP);
    if (!base) for (;;) {}
    sys_take();
    out = base+4;
""" + "\n".join(calls) + """
    *(volatile u32 *)base = 0x4c5a6f6b;
    for (;;) CUST(COLOR(0)) = 0x0f0;
}
""")
    subprocess.run(["node", "tools/build.mjs", DEMO], cwd=ROOT, check=True)
    subprocess.run(["node", CAP, DEMO, "inspect", "1000"], cwd=ROOT, check=True,
                   env={**os.environ, "CAP_SET": "AGNUS.REVISION=OCS"})
    chip = (DEMO / "check/inspect/lztest_d01000_chip.bin").read_bytes()
    if expected not in chip:
        raise SystemExit("FAIL: boot, metadata, length, guard or payload mismatch. See tools/check/lztest/check/inspect.")
    print(f"PASS: boot, pre-init metadata, {len(cases)} LZ streams and output guards")


if __name__ == "__main__":
    main()
