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
            print('clock', v[19], 'late', v[18], v[21:29], 'drawn', v[2], 'retries', v[3], 'buffer min', v[4] * 16, 'at', v[5], 'free chip/slow', v[6] * 16, v[7] * 16)
            print('snd1', v[8], 'stream read', v[9], 'stills ready', v[10:14], 'missing', v[17], 'page', v[16])
            for k in range(9):
                o = 36 + k * 4
                if v[o + 2]: print('  scene', k, 'worst', v[o], 'at', v[o + 1], 'pictures', v[o + 2], 'mean', v[o + 3] * 16)
