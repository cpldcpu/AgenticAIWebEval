"""Checks the decoded mechanism ring in a chip RAM dump against proto/mech.py:
python mech_check.py <check prefix> <frame>      (dump from capture.mjs <dir> dump <frame>)"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import mech, mech_dbg

prefix, frame = sys.argv[1], int(sys.argv[2])
r = mech_dbg.read(prefix, frame)
chip = Path(f"{prefix}_d{frame:05d}_chip.bin").read_bytes()
data = (HERE / '..' / 'data' / 'mech_ring.bin').read_bytes()
ref = mech.decode_stream(data)
a = r['ring']
bad = 0
for i, fr in enumerate(ref):
    want = np.packbits(fr.astype(np.uint8), axis=1).tobytes() if fr.dtype != np.uint8 or fr.max() <= 1 else fr.tobytes()
    got = chip[a + i * 7040: a + (i + 1) * 7040]
    if got != want:
        bad += 1
        print('frame', i, 'differs in', sum(x != y for x, y in zip(got, want)), 'bytes')
print(f'ring at ${a:x}: {len(ref)} frames compared, {bad} differ; decode took {r["decode_frames"]} frames')
