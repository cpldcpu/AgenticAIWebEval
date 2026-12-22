"""Perspective UV tables and tiled RGB4 textures. No screen frames on disk."""
from pathlib import Path
import math

import numpy as np
root=Path(__file__).parent
out=bytearray()
y,x=np.mgrid[:48,:38]
for i in range(16):
    t=i*math.pi/8
    X=(x-18.5-3*np.sin(t))/18
    Y=(y-23.5-4*np.cos(t))/36
    a=np.arctan2(Y,X)
    r=np.hypot(X,Y)
    u=128*a/(math.pi*2)+7*np.sin(t+3*r)
    v=31/np.maximum(.1,r)+3*np.sin(5*a+2*t)
    out+=(((u.astype(int)&127)+(v.astype(int)&63)*128)*2).astype('>u2').tobytes()
v,u=np.mgrid[:64,:128]
for k in range(4):
    a=u*math.pi/64
    b=v*math.pi/32
    if k==0:
        l=.45+.21*np.cos(8*a+2*b)+.19*np.sin(b*4)+.14*np.sin(4*a-3*b)
        l+=.35*(np.cos(8*a+2*b)>.94)
    if k==1:
        l=.24+.62*((u//8 ^ v//8)&1)+.14*np.sin(b*2)
        l*=.69+.31*np.sin(2*a+b)
    if k==2:
        l=(.5+.5*np.cos(6*a-2*b))**3*.6+.32+.27*np.sin(5*b+np.cos(6*a)*3)
    if k==3:
        l=.35+.26*np.sin(2*b+np.sin(5*a)*2)+.32*np.sin(12*a+2*b)
        l+=.35*(v%16<2)
    pal=['00101304709b5edefeb','00111434986df89ffb','101316837e56fb9ffe','00213615a39d9fefff'][k]
    pal=pal[:15]+'fff' if k==0 else pal
    colors=np.array([[int(c,16) for c in pal[j:j+3]] for j in range(0,18,3)])
    rgb=np.stack([np.interp(l*5,np.arange(6),p) for p in colors.T],axis=-1)
    out+=(np.rint(rgb).astype(int)@[256,16,1]).astype('>u2').tobytes()
(root/'data/maps.bin').write_bytes(out)

