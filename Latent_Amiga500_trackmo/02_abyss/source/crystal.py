"""Compile lit icosahedra into projected vertex and XOR edge commands for the blitter."""
import numpy as np
from pathlib import Path
import itertools
from paint import lz
root=Path(__file__).parent
g=(1+np.sqrt(5))/2
verts=np.array([np.roll([0.,a,b*g],i) for i in range(3) for a in [-1,1] for b in [-1,1]])
faces=[ids for ids in itertools.combinations(range(12),3) if all(np.linalg.norm(verts[a]-verts[b])<2.1 for a,b in itertools.combinations(ids,2))]
assert len(faces)==20
def rot(a,i):
    c,s=np.cos(a),np.sin(a)
    return np.roll([[c,s,0],[-s,c,0],[0,0,1]],(i,i),axis=(0,1))
data=bytearray()
for f in range(896):
    side=1 if f&1 else -1
    t=f*np.pi/112
    angle=t*side
    v=verts @ rot(angle*.75,0) @ rot(angle*.94,1) @ rot(t*.42,2)
    spread=np.sin(t*.52)*67
    scale=32+6*np.cos(2*t+side)
    xy=np.rint(v[:,:2]*(scale/(1-v[:,2:]*.13))+[160+side*spread,94+side*12*np.sin(t)]).astype(int)
    edges={}
    for ids in faces:
        a,b,c=v[list(ids)]
        n=(a+b+c)/np.linalg.norm(a+b+c)
        if n[2]<.2:continue
        l=n@[-.63,-.52,.59]
        shade=1+int(l>.06)+int(l>.58)
        for e in itertools.combinations(ids,2):
            edges[e]=edges.get(e,0)^shade
    seg=bytes(q for (a,b),m in edges.items() if m for q in (a,b,m))
    x,y=xy.T
    assert min(x)>=0 and max(x)<320 and min(y)>=0 and max(y)<187
    block=xy.astype('>i2').tobytes()+bytes([min(x)//16,max(x)//16,min(y),max(y),len(seg)//3])+seg
    assert len(block)<=136
    data+=block.ljust(136,b'\0')
(root/'data/glass.bin').write_bytes(lz(bytes(data)))

