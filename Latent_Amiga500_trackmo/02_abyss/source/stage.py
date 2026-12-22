"""Sprite control stream and a moving lens over the whale's constellations."""
from pathlib import Path
import numpy as np
from PIL import Image
import json
root=Path(__file__).parent
# 144 vertical slots, 168 frames. Four control bytes per instance.
shoal=bytearray()
for f in range(168):
    t=f*np.pi/84
    for i in range(6):
        for j in range(24):
            y=62+j*9+round(1.4*np.sin(j*.5+t+i))
            a=t+i*np.pi/3+j*.19
            x=282+round(94*np.sin(a)+38*np.sin(t*2-j*.27)+12*np.cos(3*a))
            shoal.extend([y&255,x>>1,(y+6)&255,((y>>6)&4)|(((y+6)>>7)&2)|(x&1)])
(root/'data/shoal.bin').write_bytes(shoal)
# Each table is just a different camera. The two sources are sampled in real time.
lens=bytearray()
Y,X=np.mgrid[:48,:38]
for i in range(24):
    a=i*np.pi/12
    x=(X-18.5)*2
    y=Y-23.5
    mag=1.5+.85*np.sin(a)+.008*(x*x+y*y)**.5
    u=64+mag*(x*np.cos(a)-y*np.sin(a))
    v=32+mag*(x*np.sin(a)+y*np.cos(a))
    lens+=(((u.astype(int)&127)+(v.astype(int)&63)*128)*2).astype('>u2').tobytes()
for n in ('whale','surface'):
    a=np.asarray(Image.open(root/f'art/{n}.png').convert('RGB').resize((128,64),Image.Resampling.LANCZOS))
    rgb=np.round(a/17).astype(int)
    lens+=(rgb@[256,16,1]).astype('>u2').tobytes()
(root/'data/lens.bin').write_bytes(lens)
files=['surface','reef','shoal','city','maps','glass','whale','lens']
(root/'disk.json').write_text(json.dumps(dict(files=[dict(name=n,path='data/'+n+'.bin',pack=n=='reef') for n in files]),indent=2))
