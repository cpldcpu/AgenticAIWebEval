"""Check the release deadlines and both trefoil passes against headless PAL captures."""
from gen import root,project,texture,pal,N,position
import numpy as np
from PIL import Image
import argparse
import struct
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--build',action='store_true',help='use the development inspect dump instead of the release dump')
args=parser.parse_args()
check=root.parent/'check'
def frame(f):
    return np.asarray(Image.open(check/f'prism_f{f:05}.png').convert('RGB'))[36:548,62:702]
start=next(f for f in range(4585,4598) if frame(f)[220,60,2]<60)
print('First visible frame',start)
prefix='prism' if args.build else 'prism_release'
bank=(check/f'inspect/{prefix}_d08200_slow.bin').read_bytes()
d=struct.unpack_from('>32H',bank,bank.rindex(b'DBG!'))
print('Last frame index',d[3],'peak render ticks',d[7],'misses',d[10])
print('Peak VBL ticks',max(d[20:28]),'load retries',d[30])
assert d[2]==11 and d[3]==575 and d[10]==0 and 0<d[7]<28376
assert d[29]==7679 and not d[28] and 0<max(d[20:28])<14188
for ready,deadline in zip(d[13:20],[768,1920,3456,4178,4178,4223,5760]):
    assert 0<ready<deadline,(ready,deadline)
# Identify the captured RGB values independently of the projection. Some
# channels differ by up to three levels according to vAmiga's colour conversion.
rgb4=np.array(pal)[:,None]>>np.array([8,4,0])&15
rgb=np.array([0,0,0,28,43,56,72,89,106,123,141,159,178,197,216,236])[rgb4]
poses=[project(i) for i in range(N)]
textures=[texture(i) for i in range(3)]
errors=0
for f in range(576):
    k=[0,1,2,1,2,0][f//96]
    if f==288:rgb[1:]=np.roll(rgb[1:],1,axis=1)
    uv=poses[f%N]
    texel=textures[k][uv+(((f if f<288 else -f)%32)*16 if k else 0)]
    expected=np.repeat(np.repeat(rgb[texel],np.tile([6,4,6],32),axis=0),8,axis=1)
    for field in [2*f,2*f+1]:
        dx,dy=position(field%576)
        if f>=288:dx=-dx
        y,x=np.nonzero(uv)
        assert x.min()*4+dx>=0 and x.max()*4+dx<=316,(field,x.min(),x.max(),dx)
        actual=frame(start+field)
        shifted=np.roll(expected,(2*dy,2*dx),axis=(0,1))
        tolerance=1 if f<288 else 3
        diff=np.max(abs(shifted.astype('int16')-actual),axis=2)>tolerance
        if diff.any() and errors==0:print('First mismatch',field,np.argwhere(diff)[0],diff.sum())
        errors+=diff.sum()
print('Mismatched display pixels',errors,'of',1152*640*512)
assert errors==0



