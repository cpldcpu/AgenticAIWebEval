"""Compile visible UV spans for a knotted tube. Never bake RGB frames."""
from pathlib import Path
import math,struct,json,sys
import numpy as np
root=Path(__file__).parent
N=144
def position(field):
    a=field*math.tau/576
    swing=math.cos(2*a)
    return round(76*swing*math.cos(3*a)),round(35*swing*math.sin(5*a)-6)
def rx(t):
    c,s=math.cos(t),math.sin(t)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(t):
    c,s=math.cos(t),math.sin(t)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(t):
    c,s=math.cos(t),math.sin(t)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def norm(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)
Y,X=np.mgrid[:96,:80]
ray=norm(np.stack([X-39.5,(Y-47.5)/1.5,np.full_like(X,85.)],-1))
def project(i):
    # Threefold rotational symmetry. One third turn closes the loop.
    t=i*math.tau/N
    rot=rx(.38+.65*np.sin(t))@ry(.52*np.sin(2*t))@rz(t/3)
    a=np.arange(960)*math.tau/960
    r=2.02+.83*np.cos(3*a)
    center=np.stack([r*np.cos(2*a),r*np.sin(2*a),.96*np.sin(3*a)],-1)@rot.T
    tangent=norm(np.roll(center,-1,axis=0)-np.roll(center,1,axis=0))
    right=norm(np.cross(tangent,rot[:,2]))
    up=np.cross(tangent,right)
    center[:,2]+=10.1/(.735-.29*np.cos(2*t))
    radius=.46
    # Ray intersection with the swept sphere envelope. The nearest hit wins,
    # including through the holes. Keep the centreline coordinate for texturing.
    depth=np.full((96,80),1e5)
    ring=np.zeros((96,80),int)
    for j,c in enumerate(center):
        x,y=(c[:2]*[85,127.5]/c[2]+[39.5,47.5]).astype(int)
        sl=np.s_[max(0,y-13):y+15,max(0,x-9):x+11]
        d=ray[sl]@c
        disc=d*d-c@c+radius**2
        z=d-np.sqrt(np.maximum(0,disc))
        front=(disc>=0)&(z<depth[sl])
        depth[sl][front]=z[front]
        ring[sl][front]=j
    hit=depth<100
    n=norm(ray*depth[:,:,None]-center[ring])
    def dot(v):return (n*v).sum(axis=-1)
    angle=np.arctan2(dot(up[ring]),dot(right[ring]))
    v=np.floor(angle*16/math.tau).astype(int)&15
    u=((ring*12*32)//960)&31
    light=np.clip(dot(norm(np.array([-.45,-.66,-.8])))*.68+.26,0,1)
    highlight=np.maximum(0,dot(norm(np.array([-.24,-.36,-1]))))**18
    rim=(1-np.abs(dot(ray)))**3
    shade=np.clip(np.rint(5*light+2*highlight+3*rim),0,6).astype(int)
    return np.where(hit,512+shade*1024+16*u+v,0)
def stream(addr,prev):
    def covered(a):return (a.reshape(-1,4)!=0).any(axis=1)
    dirty=np.flatnonzero(covered(prev)&~covered(addr))
    raw=bytearray((dirty*8).astype('>u2').tobytes()+b'\xff\xff')
    for y,row in enumerate(addr):
        cols=(row.reshape(20,4)!=0).any(axis=1)
        ends=np.flatnonzero(np.diff(np.r_[False,cols,False]))
        for lo,hi in zip(ends[::2],ends[1::2]):
            raw+=struct.pack('>HH',(y*20+lo)*8,hi-lo)
            raw+=(row[4*lo:4*hi]*4).astype('>u2').tobytes()
    return raw+b'\xff\xff'
def texture(style):
    # Each light level has a duplicated tile so a single base address scroll
    # wraps within its shade. Zero addresses have a blank leading page.
    arr=np.zeros(7680,dtype=int)
    u,v=np.mgrid[:32,:16]
    for s in range(7):
        a=(v+u//4)%8
        if style==0:
            val=np.where(((u//8)^(v//4))&1,8+s,1+s)
            val[(u%8==0)|(v%4==0)]=15
        elif style==1:
            val=np.where((a>=2)&(a<=4),8+s,1+s)
            val[(u%16==0)|(a==0)]=1+s//2
            val[(u%16==1)&(s>=3)]=15
        else:
            val=np.where(((u-abs(v%8-4))%16)<5,8+s,1+s)
            val[u>=29]=1+s//2
            val[((u==29)|(u==0))&(s>=4)]=15
        arr[512+s*1024:512+(s+1)*1024]=np.tile(val.flatten(),2)
    return arr
pal=[0x013,0x114,0x225,0x247,0x17a,0x2ad,0x7ef,0xdff,0x412,0x823,0xb34,0xe54,0xf96,0xfd9,0xffd,0xfff]
if __name__=='__main__':
    sys.path.insert(0,str(root.parents[1]/'tools'))
    from lzmain import encode
    files=[]
    poses=[project(i) for i in range(N)]
    positions=[position(i) for i in range(576)]
    for i,(dx,dy) in enumerate(positions):
        y,x=np.nonzero(poses[(i//2)%N])
        assert x.min()*4+dx>=0 and x.max()*4+dx<=316,(i,dx)
        assert y.min()*8/3+dy>=0 and (y.max()+1)*8/3+dy<=256,(i,dy)
    print('occupied',min(np.count_nonzero(a) for a in poses),max(np.count_nonzero(a) for a in poses))
    print('bounds',np.argwhere(np.any(poses,axis=0)).min(0),np.argwhere(np.any(poses,axis=0)).max(0))
    frames=[stream(a,poses[i-1]) for i,a in enumerate(poses)]
    for part in range(4):
        chunk=frames[part*36:part*36+36]
        off=4*len(chunk)
        block=b''
        for frame in chunk:
            block+=struct.pack('>I',off)
            off+=len(frame)
        block+=b''.join(chunk)
        name='turn'+str(part)
        packed=struct.pack('>I',len(block))+encode(block)
        assert len(packed)<=122880
        (root/f'data/{name}.bin').write_bytes(packed)
        files.append(dict(name=name,path='data/'+name+'.bin',pack=False))
        print(name,len(block),'->',len(packed),'bytes, peak frame',max(map(len,chunk)))
        files[-1]['decoded']=len(block)
    (root/'disk.json').write_text(json.dumps(dict(main_pack='lz',files=files),indent=2))
    with open(root/'src/tables.h','w') as f:
        print('// Generated by gen.py\nstatic const u32 sizes[]={'+','.join(str(item['decoded']) for item in files)+'};',file=f)
        print('static const u16 colors[]={'+','.join(map(str,pal))+'};',file=f)
        print('static const s8 pan[576][2]={'+','.join('{%d,%d}'%p for p in positions)+'};',file=f)
        print('static const u8 tiles[3][7680]={',file=f)
        for k in range(3):print('{'+','.join(map(str,texture(k)))+'},',file=f)
        print('};',file=f)
