"""M2 debug block reader: python music_dbg.py <check prefix> f1 f2 ...   (prefix e.g. 03_offset/check/offset)
Prints the music fields of OFFSET's debug block (main.c) from `capture.mjs 03_offset dump` files."""
import struct, sys
from pathlib import Path

N = 128
M2 = {48: 'mix_under', 49: 'mix_max', 50: 'mix_max_p0', 51: 'mix_max_p1', 52: 'mix_max_p2', 53: 'mix_unloaded', 54: 'gap_spins',
      55: 'song_frame', 56: 'bar', 57: 'row', 58: 'mf', 59: 'w_hi', 60: 'w_lo', 61: 'ring_hi', 62: 'ring_lo', 63: 'la_min', 64: 'la_max',
      65: 'rep_unloaded', 66: 'song_end', 67: 'start_frame', 68: 'run_bass_echo', 69: 'run_none', 70: 'run_bass', 71: 'run_echo',
      72: 'idle_min_p0', 73: 'idle_min_p1', 74: 'idle_min_p2', 75: 'idle_last_p0', 76: 'idle_last_p1', 77: 'idle_last_p2', 78: 'idle_nomusic',
      110: 'music_ab_max', 111: 'retrigs', 112: 'mix_endline', 113: 'mix_runs', 114: 'cue_bar', 115: 'cue_kick', 116: 'cue_snare',
      117: 'cue_bass', 118: 'cue_lead', 119: 'cue_top', 120: 'hdr_late', 18: 'rb_end_line',
      36: 'over3100', 37: 'worst_mf', 121: 'h2560', 122: 'h3072', 123: 'h3584', 124: 'h4096', 2: 'part', 3: 'frame', 4: 'ticks', 5: 'late', 6: 'eff', 7: 'max0', 8: 'max1', 9: 'max2', 10: 'effmax0', 11: 'effmax1', 12: 'effmax2',
      13: 'top', 14: 'phase', 15: 'clock', 16: 'entry_line', 17: 'end_line', 21: 'files', 31: 'retries', 43: 'first0', 44: 'first1', 45: 'first2'}


def read(prefix, frame):
    best = None
    for bank in ('slow', 'chip'):
        p = Path(f"{prefix}_d{frame:05d}_{bank}.bin")
        if not p.exists():
            continue
        d = p.read_bytes()
        i = 0
        while True:
            i = d.find(b'DBG!', i)
            if i < 0:
                break
            if i + 2 * N <= len(d):
                w = struct.unpack_from(f">{N}H", d, i)
                if best is None or w[3] >= best[1][3]:
                    best = (bank, w, i)
            i += 4
    if best is None:
        raise ValueError(f'no DBG! block for frame {frame}')
    bank, w, i = best
    r = {M2.get(k, f'w{k}'): v for k, v in enumerate(w)}
    r['_w'] = w
    r['mix_w'] = (w[59] << 16) | w[60]
    r['ring'] = (w[61] << 16) | w[62]
    return r


if __name__ == '__main__':
    for f in map(int, sys.argv[2:]):
        r = read(sys.argv[1], f)
        print(f'--- dump {f}')
        w = r['_w']
        print(' '.join(f'{k}={v}' for k, v in r.items() if not k.startswith('_') and not k.startswith('w')))
        print('kernels: control %d (rows %d voices %d bass_echo %d) source prep+post %d fused %d bass %d echo %d | startup: run %d la_max %d music_ab %d' % tuple(w[i] for i in (121, 32, 33, 34, 35, 122, 123, 124, 125, 126, 127)))
        print('per-file load margins moved to the LDG! block (src/sched.c): python proto/ldgread.py <prefix> <frame>, checker: python proto/schedule.py <prefix> <frame>')
