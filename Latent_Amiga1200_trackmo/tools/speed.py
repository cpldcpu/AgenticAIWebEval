"""speed.py <chip.bin>...: the results of 00_speed out of memory dumps, as clocks per step at the machine's own speed and as megabytes a second"""
import struct, sys
N = ['empty loop', 'add.l', 'muls.w', 'muls.l', 'divu.w', 'read long', 'read, cached', 'write long', 'copy long', 'texture pixel']; BYTES = [0, 0, 0, 0, 0, 4, 4, 4, 4, 1]
def show(d, name):
    i = d.find(b'DBG!DONE')
    if i < 0: print(name, 'no result'); return
    v = struct.unpack_from('>56I', d, i); mhz = 50 if v[4] & 4 else 14.18758
    print(f'{name}: chip free {v[2]}, fast free {v[3]}, processor flags {v[4]:04x}, fast buffer {v[5]:08x}, program at {v[6]:08x}; clocks at {mhz} MHz')
    for t in range(10):
        s = f'  {N[t]:14}'
        for k, w in enumerate(('off/chip', 'off/fast', 'on/chip', 'on/fast')):
            x = v[16 + k * 10 + t]
            if not x: continue
            n = 16384 if t == 0 else 16384; us = x / .709379 / n; s += f'  {w} {us * mhz:6.2f}' + (f' ({BYTES[t] / us:5.2f} MB/s)' if BYTES[t] else ' ' * 13)
        print(s)
if __name__ == '__main__':
    for f in sys.argv[1:]: show(open(f, 'rb').read(), f.split('/')[-1])
