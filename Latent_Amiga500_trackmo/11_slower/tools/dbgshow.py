"""What the show counted: free memory, late pictures, when things were loaded"""
import glob, struct, os, time
for p in sorted(glob.glob('11_slower/check/inspect/*slow.bin') + glob.glob('11_slower/check/inspect/*chip.bin')):
    if time.time() - os.path.getmtime(p) > 170: continue
    d = open(p, 'rb').read(); a = -1
    while (a := d.find(b'DBG!', a + 1)) >= 0:
        v = struct.unpack('>128H', d[a:a + 256])
        if v[6]: print(p[-15:-4], 'field', v[2], 'late', v[18], '(glass', v[25], ') pos %.2f' % (v[17] / 256), 'free', v[6] * 16, v[7] * 16, 'retries', v[3], 'start', v[8], '01 ready', v[9], 'all', v[10], 'dived', v[11], 'ring', v[12], '01 back', v[13], 'glass end', v[14], 'credits', v[15], 'pieces', v[72:77], 'vblank n/z/g', v[61:64], v[65:68], 'glass ticks', v[36:40])
