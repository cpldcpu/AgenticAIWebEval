"""M6/M7 debug block reader: python mech_dbg.py <check prefix> f1 f2 ...   (prefix e.g. d:/tmp/m67/03_offset/check/offset)
Prints the mechanism / type block (mdbg[] in mech.c, marker 'M67!') and the main debug block's late-frame counters from
`capture.mjs <dir> dump` files."""
import struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import music_dbg

N = 64
NAMES = {2: 'ring_hi', 3: 'ring_lo', 4: 'decode_frames', 5: 'decoded', 6: 'mech_frames', 7: 'mech_max_ticks', 8: 'mech_closed_max',
         10: 'page_hi', 11: 'page_lo', 12: 'colo_frames', 13: 'colo_max', 14: 'glyph_work_max', 15: 'list_build_max',
         16: 'ph', 17: 'lag', 18: 'shutter_h', 19: 'glyphs', 20: 'page', 21: 'note', 22: 'fade_w', 23: 'fade_k', 24: 'colo_text_max', 30: 'glyph_over1500', 31: 'glyph_over100'}


def read(prefix, frame):
    best = None
    for bank in ('chip', 'slow'):
        p = Path(f"{prefix}_d{frame:05d}_{bank}.bin")
        if not p.exists():
            continue
        d = p.read_bytes()
        i = 0
        while True:
            i = d.find(b'M67!', i)
            if i < 0:
                break
            if i + 2 * N <= len(d):
                w = struct.unpack_from(f">{N}H", d, i)
                if best is None or w[6] >= best[1][6] or w[12] >= best[1][12]:
                    best = (bank, w, i)
            i += 4
    if best is None:
        raise ValueError(f'no M67! block for frame {frame}')
    w = best[1]
    r = {NAMES.get(k, f'w{k}'): v for k, v in enumerate(w) if k in NAMES}
    r['ring'] = (w[2] << 16) | w[3]
    r['page'] = (w[10] << 16) | w[11]
    r['_w'] = w
    return r


if __name__ == '__main__':
    for f in map(int, sys.argv[2:]):
        r = read(sys.argv[1], f)
        m = music_dbg.read(sys.argv[1], f)
        print(f'--- dump {f}: song_frame {m["song_frame"]} part {m["part"]} late {m["late"]} mix_under {m["mix_under"]} mix_unloaded {m["mix_unloaded"]} '
              f'rep_unloaded {m["rep_unloaded"]} max_ticks {m["ticks"]}')
        print(' '.join(f'{k}={v}' for k, v in r.items() if not k.startswith('_')))
