# Captures of the build: contact sheet of check/inspect and the program's own debug block from the last memory dump.
import sys, glob, os, struct
from PIL import Image
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
frames = [int(f) for f in sys.argv[1].split(',')]; cols = int(sys.argv[2]) if len(sys.argv) > 2 else 4
def find(f, ext): return [p for p in glob.glob(f'{here}/check/inspect/*') if str(f) in os.path.basename(p) and p.endswith(ext)]
ims = [Image.open(find(f, '.png')[0]).convert('RGB') for f in frames]
w, h = ims[0].size; s = 1 if len(ims) < 3 else .6; w, h = int(w * s), int(h * s)
sheet = Image.new('RGB', (w * cols, h * -(-len(ims) // cols)))
for i, im in enumerate(ims): sheet.paste(im.resize((w, h)), (i % cols * w, i // cols * h))
sheet.save(f'{here}/check/peek.png')
for f in frames[-1:]:
    for p in glob.glob(f'{here}/check/inspect/*'):
        if str(f) not in os.path.basename(p) or p.endswith('.png'): continue
        d = open(p, 'rb').read(); a = -1
        while (a := d.find(b'\x44\x42\x47\x21', a + 1)) >= 0:
            if a & 1: continue
            v = struct.unpack('>128H', d[a:a + 256])
            print(os.path.basename(p), f'{a:x}', 'peak', v[2:7], 'late', v[18], v[34:39], 'clock', v[19], 'retries', v[104], 'lightlate', v[105], 'starved', v[106], 'ringmin', v[107], 'lead', v[108], 'window', v[109], 'chip/slow free', v[110] * 16, v[111] * 16)
            print('  extra', v[112:120], 'late at', [(v[56 + i * 2], v[57 + i * 2]) for i in range(min(12, v[18]))]); print('  jobs', [x for x in v[80:104] if x])
