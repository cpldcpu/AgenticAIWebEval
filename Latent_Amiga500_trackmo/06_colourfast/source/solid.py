"""The solid chameleon: a low-poly model turned in perspective; hidden surfaces are removed here, once. What is left of a
picture are the borders between two colours, as straight pieces. python solid.py shows them drawn the way the demo does"""
import numpy as np
from numba import njit
W,H,PICS=320,200,48
def ring(c,u,v,ru,rv,n,ph=0): a=(np.arange(n)+ph)*2*np.pi/n; return c+np.outer(np.cos(a)*ru,u)+np.outer(np.sin(a)*rv,v)
class Mesh:
    def __init__(s): s.f=[]                                  # (points, material)
    def poly(s,p,m): s.f.append((np.asarray(p,float),m))
    def tube(s,rings,mat,cap=(1,1)):
        n=len(rings[0])
        for i in range(len(rings)-1):
            for j in range(n):
                k=(j+1)%n; m=mat(i,j) if callable(mat) else mat; a,b,c,d=rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]
                s.poly([a,b,c],m); s.poly([a,c,d],m)
        for r,on,m in ((rings[0][::-1],cap[0],0),(rings[-1],cap[1],len(rings)-2)):
            if on:
                c=r.mean(0); mm=mat(m,0) if callable(mat) else mat
                for j in range(n): s.poly([c,r[j],r[(j+1)%n]],mm)
    def flip(s): s.f+= [(p[::-1]*[-1,1,1],m) for p,m in s.f]
X=np.array([1.,0,0])
def along(path,rx,ry,n=6,ph=.5):
    """rings around a path in the plane x = 0; rx sideways, ry in the plane"""
    p=np.array(path,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; out=[]
    for c,d,a,b in zip(p,t,rx,ry): out.append(ring(np.array([0,c[1],c[0]]),X,np.array([0,d[0],-d[1]]),a,b,n,ph))
    return out
def chameleon():
    # z: forward, y: up. materials 0 green, 1 lime stripes, 2 orange (eyes, crest), 3 branch
    m=Mesh()
    body=[(-2.5,.35),(-1.9,.62),(-1.0,.95),(0,1.08),(.9,.95),(1.5,.72),(1.95,.62)]
    m.tube(along(body,[.16,.42,.62,.68,.6,.45,.36],[.2,.52,.82,.92,.8,.58,.44],8,0),lambda i,j:i%2,(0,0))
    head=[(1.95,.62),(2.25,.72),(2.7,.72),(3.15,.55),(3.5,.42)]
    m.tube(along(head,[.36,.5,.5,.34,.12],[.44,.6,.52,.32,.12],8,0),0,(0,1))
    # the casque: a crest from the forehead back over the neck
    for sx in (1,-1):
        a,b,c,d=[0,1.22,2.85],[0,2.05,1.55],[sx*.46,.95,2.35],[sx*.3,1.05,1.7]
        for q,mm in (([a,b,c],0),([b,d,c],1)): m.poly(q if sx>0 else q[::-1],mm)
    # the tail: a coil under the branch end
    th=np.linspace(0,1,17); ang=np.pi*.5+th*np.pi*2*1.55; r=1.08*(1-th*.80); path=[(-2.5-0.55*np.minimum(1,0)+(-1)*np.sin(0),.35)]
    cz,cy=-2.75,-.72; tail=[(cz+ rr*np.cos(a),cy+rr*np.sin(a)) for a,rr in zip(ang,r)]; w=np.linspace(.2,.07,17)
    m.tube(along([(-2.05,.52)]+tail,np.r_[.24,w],np.r_[.28,w],5),lambda i,j:(i//2)%2,(0,1))
    # legs and hands, one side; the other one is its mirror
    leg=Mesh()
    def limb(pts,r,mat):
        p=np.array(pts,float); out=[]
        for i,c in enumerate(p):
            t=p[min(i+1,len(p)-1)]-p[max(i-1,0)]; t/=np.linalg.norm(t); u=np.cross(t,[.2,.1,1.]); u/=np.linalg.norm(u); out.append(ring(c,u,np.cross(t,u),r[i],r[i],4))
        leg.tube(out,mat)
    limb([(.45,.75,1.35),(1.12,.05,1.75),(.62,-.52,1.45),(.2,-.92,1.5)],[.26,.2,.15,.2],0)
    limb([(.4,.55,-1.3),(1.15,-.02,-1.0),(.62,-.52,-1.45),(.2,-.92,-1.35)],[.3,.22,.15,.2],0)
    e=np.array([.42,.82,2.62]); o=np.array([1,.12,.18]); o/=np.linalg.norm(o); u=np.cross(o,[0,1,0]); u/=np.linalg.norm(u); v=np.cross(o,u)
    eye=[ring(e+o*k,u,v,q,q,7) for k,q in ((0,.34),(.17,.27),(.30,.12))]
    leg.tube(eye,lambda i,j:1 if i==0 else 2,(0,1))
    leg.flip(); m.f+=leg.f
    m.tube([ring(np.array([0,-1.12,z]),X,np.array([0,1.,0]),q,q,6) for z,q in ((-3.6,.13),(-1.2,.22),(1.2,.26),(3.7,.2))],3)
    return m
NC=(5,4,2,3); BASE=(1,6,11,13)                               # shades of each material and its first colour; 15 of them
@njit(cache=True)
def raster(P,col,W,H):
    im=np.full((H,W),8,np.uint8); zb=np.full((H,W),1e9)
    for f in range(len(P)):
        a,b,c=P[f,0],P[f,1],P[f,2]; ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(ar)<1e-6: continue
        x0=max(0,int(min(a[0],b[0],c[0]))); x1=min(W-1,int(max(a[0],b[0],c[0]))+1); y0=max(0,int(min(a[1],b[1],c[1]))); y1=min(H-1,int(max(a[1],b[1],c[1]))+1)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                u=((b[0]-x)*(c[1]-y)-(b[1]-y)*(c[0]-x))/ar; v=((c[0]-x)*(a[1]-y)-(c[1]-y)*(a[0]-x))/ar; w=1-u-v
                if u>=0 and v>=0 and w>=0:
                    z=1/(u/a[2]+v/b[2]+w/c[2])
                    if z<zb[y,x]: zb[y,x]=z; im[y,x]=col[f]
    return im
def picture(m,th):
    s,c=np.sin(th),np.cos(th); tl=.20; st,ct=np.sin(tl),np.cos(tl); P=[]; col=[]; L=np.array([0,.80,-.60])      # light from above and from us: the same for both sides
    for p,mt in m.f:
        q=np.stack([p[:,0]*c+(p[:,2]-.25)*s,p[:,1],-p[:,0]*s+(p[:,2]-.25)*c],1); q=np.stack([q[:,0],q[:,1]*ct+q[:,2]*st,-q[:,1]*st+q[:,2]*ct],1)
        n=np.cross(q[1]-q[0],q[2]-q[0]); l=np.linalg.norm(n)
        if l<1e-9: continue
        n/=l; cen=q.mean(0)+[0,0,11]; n=-n if n@cen>0 else n          # every face looks at us; the depth buffer sorts them
        k=np.clip((n@L)*.62+.36,0,.999); sh=int(k*NC[mt]); sh+=(mt==1 and sh>1); z=q[:,2]+11; P.append(np.stack([W/2+q[:,0]*366/z,H/2+3-q[:,1]*366/z,z],1)); col.append(BASE[mt]+sh)
    return raster(np.array(P),np.array(col,np.uint8),W,H)
def clean(im,least=3):
    im=im.copy()
    for y in range(H):
        r=im[y]; e=np.r_[0,np.flatnonzero(np.diff(r.astype(int)))+1,W]; runs=[[a,b] for a,b in zip(e[:-1],e[1:])]
        for a,b in runs:
            if b-a<least and a>0: r[a:b]=r[a-1]
        r[0]=8
    return im
def pieces(im,tol=.75):
    """borders -> [x (8.8 at the first row), step (8.8), y, rows, colour left, colour right]"""
    live={}; done=[]
    for y in range(H+1):
        row=[] if y==H else [(x+1,int(im[y,x]),int(im[y,x+1])) for x in np.flatnonzero(np.diff(im[y].astype(int)))]
        new={}; used=set()
        for x,l,r in row:
            best=None
            for key,(pts,ll,rr) in live.items():
                if key in used or (ll,rr)!=(l,r): continue
                g=pts[-1]-(pts[-2] if len(pts)>1 else pts[-1]); d=min(abs(x-pts[-1]),abs(x-pts[-1]-g))
                if d<14 and (best is None or d<best[0]): best=(d,key)
            if best: used.add(best[1]); q=live[best[1]]; q[0].append(x); new[best[1]]=q
            else: new[(y,x)]=([x],l,r)
        for key,q in live.items():
            if key not in new: done.append((key[0],q))
        live=new
    out=[]
    for y0,(pts,l,r) in done:
        i=0
        while i<len(pts):                                    # as long a straight piece as stays within tol of every row
            lo,hi=-1e9,1e9; j=i+1; x0=pts[i]+.5; best=0.
            while j<len(pts):
                a,b=(pts[j]+.5-tol-x0)/(j-i),(pts[j]+.5+tol-x0)/(j-i); nl,nh=max(lo,a),min(hi,b)
                if nl>nh: break
                lo,hi=nl,nh; best=(lo+hi)/2; j+=1
            s=int(round(best*256)); out.append((int(x0*256),s,y0+i,j-i,l,r)); i=j
    return out
def draw(ps):
    im=np.zeros((H,W),np.uint8); e=np.full((H,W),-1,int)
    for x,s,y,n,l,r in ps:
        for i in range(n):
            q=(x+s*i)>>8
            if 0<=q<W: e[y+i,q]=r if e[y+i,q]<0 else e[y+i,q]|r
    for y in range(H):
        c=8
        for x in range(W):
            if e[y,x]>=0: c=e[y,x]
            im[y,x]=c
    return im
def frames():
    m=chameleon(); out=[]
    for i in range(PICS//2+1): out.append(pieces(clean(picture(m,i*2*np.pi/PICS))))
    return out
# number: 1-5 skin, 6 7 9 10 stripes, 11 12 eyes and crest, 13-15 branch, 8 the background (from the copper). One component is
# missing in each set: it is the one the held pixels keep at zero
SETS=[[0,0x040,0x160,0x180,0x3a0,0x6d0,0x560,0x980,0,0xbb0,0xff0,0xa30,0xf80,0x310,0x620,0x940],
 [0,0x402,0x604,0x906,0xc08,0xf0a,0x205,0x50a,0,0x80d,0xb0f,0x90f,0xf0f,0x203,0x305,0x508],
 [0,0x300,0x600,0x920,0xc30,0xf50,0x740,0xa70,0,0xda0,0xff0,0x0a0,0x5f0,0x210,0x420,0x740]]
SKY=[(0x100,0x310,0x730),(0x001,0x104,0x509),(0x010,0x130,0x250)]
def packed():
    """big-endian: offsets of the pictures, then for each one: pieces, and field by field y steps, rows, colours, x, steps"""
    fr=frames(); out=[]; 
    for f in fr:
        f=sorted(f,key=lambda p:(p[2],p[0])); a=np.array(f); y=np.diff(np.r_[0,a[:,2]])
        x=np.clip(a[:,0]//2,0,40959).astype('>u2').tobytes(); s=np.clip(a[:,1],-32767,32767).astype('>i2').tobytes()
        b=bytes([len(f)>>8,len(f)&255])+bytes(y.astype(np.uint8))+bytes(a[:,3].astype(np.uint8))+bytes((a[:,4]<<4|a[:,5]).astype(np.uint8)); b+=bytes(len(b)&1)+x[0::2]+x[1::2]+s[0::2]+s[1::2]; out.append(b)
    off=np.cumsum([len(fr)*2]+[len(b) for b in out[:-1]]); return off.astype('>u2').tobytes()+b''.join(out)
if __name__=='__main__':
    import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools')); from lzmain import encode as lz
    b=packed(); print('bytes',len(b),'packed',len(lz(b)))
    from PIL import Image
    fr=frames(); n=[len(f) for f in fr]; r=[sum(p[3] for p in f) for f in fr]; print('faces',len(chameleon().f),'pieces',min(n),max(n),sum(n),'rows',min(r),max(r))
    PAL=SETS[0][:]; PAL[8]=0x100; pal=np.array([[(p>>8)*17,(p>>4&15)*17,(p&15)*17] for p in PAL],np.uint8); ims=[pal[draw(fr[i])] for i in range(0,25,3)]
    Image.fromarray(np.vstack([np.hstack(ims[i:i+3]) for i in (0,3,6)])).save('art/solid_view.png')
