"""match.py: the last photograph beside the first pictures of the vector glass -> check/m/cmp.png"""
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path.insert(0, 'source'); import numpy as np, glass as g, vec; from PIL import Image; os.chdir('..'); os.makedirs('check/m', exist_ok=True)
z = np.load('source/data/zoom.npz'); im = (z['pal'][z['o'][8]][28:228, 56:376] * 17).astype(np.uint8); back = np.load('source/data/back.npy'); S = Image.new('RGB', (1920, 1200)); S.paste(Image.fromarray(im).resize((960, 600), 0), (0, 0))
for k, f in enumerate((0, 1, 3)):
    t = vec.picture(g.scene(f), g.W, g.H, g.FOCAL, g.CX, g.CY, near=g.NEAR, truth=True)[:140]; o = np.zeros((200, 320, 3)); o[:] = back[:, None] * 17
    for c, v in g.COL.items(): o[:140][t == c] = np.array(v) * 17
    for a, b in zip(*g.drops(f)):
        if 0 < b < 140: o[b, a] = (220, 40, 60)
    S.paste(Image.fromarray(o.astype(np.uint8)).resize((960, 600), 0), ((k + 1) % 2 * 960, (k + 1) // 2 * 600))
S.save('check/m/cmp.png')
