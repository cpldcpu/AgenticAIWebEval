"""check.py ROOM PREFIX: compares captured pictures (PREFIX_fNNNNN.png) with the room's plan. The room's frame number is found by trying near the count in the watch file"""
import glob, importlib.util, os, sys, numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); room, pre = sys.argv[1:3]; sys.path[:0] = [H + f'/rooms/{room}', H + '/art']
spec = importlib.util.spec_from_file_location('chk', H + f'/rooms/{room}/chk.py'); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
w = {int(l.split(',')[0]): list(map(int, l.split(',')[1:])) for l in open(pre + '_watch.csv') if l[0].isdigit()}; n = lambda q: np.where((q & 15) == 0, 0, q & 127); r = []
for f in sorted(glob.glob(pre + '_f*.png')):
    a = n(np.asarray(Image.open(f))); k = int(f[-9:-4]); r.append(C.compare(a, w[k], n)); print(k, *r[-1])
