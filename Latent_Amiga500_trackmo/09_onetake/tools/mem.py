# The free memory blocks of exec in a dump: tools/mem.py <chip.bin> <slow.bin>
import struct, sys
c, d = (open(f, 'rb').read() for f in sys.argv[1:3])
L = lambda a: struct.unpack('>I', d[a - 0xc00000:a - 0xc00000 + 4] if a >= 0xc00000 else c[a:a + 4])[0]
h = L(L(4) + 322)
while L(h):
    print('memory', hex(L(h + 20)), hex(L(h + 24)), 'free', L(h + 28)); k = L(h + 16)
    while k: print('   block', hex(k), L(k + 4)); k = L(k)
    h = L(h)
