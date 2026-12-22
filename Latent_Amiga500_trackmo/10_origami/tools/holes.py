# where the edges of a picture do not add up: tools/holes.py city 7,43,...
import sys, os, warnings; warnings.filterwarnings('ignore')
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/../source'); sys.path.insert(0, '.')
import numpy as np, vec
m = __import__(sys.argv[1])
for f in [int(x) for x in sys.argv[2].split(',')]:
    F = m.scene(f); F = F[0] if isinstance(F, tuple) else F
    pic, _ = vec.picture([x for x in F if len(x) == 4], m.W, m.H, m.FOCAL, m.CX, m.CY, 0, getattr(m, 'NEAR', .05), [x for x in F if len(x) == 3]); e, p = vec.tidy(pic, m.W, m.H, .05); s = {}
    for (a, q), x in e.items(): s[a] = s.get(a, 0) ^ x; s[q] = s.get(q, 0) ^ x
    print(f)
    for k, v in s.items():
        if v: print('   ', v, [round(float(z), 2) for z in p[k]], str(k)[:150])
