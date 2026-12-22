"""Pictures for the two-world stage: four colours a raster line for the bright world (two of them change
from one line to the next), and the two-plane night worlds."""
from pathlib import Path
import sys, numpy as np, numba as nb
from PIL import Image
from scipy import ndimage as ni
H=Path(__file__).resolve().parent; ART=H/'art/codex'
sys.path.insert(0,str(H.parents[1]/'tools')); from lzmain import encode as lz
def be(a): return np.asarray(a).astype('>u2').tobytes()
def load(n): return Image.open(ART/(n+'.png')).convert('RGB')
def bits(a): return np.packbits(np.asarray(a).astype(np.uint8),axis=-1)
@nb.njit(cache=True)
def _fit(px,keep,iters):
    """two new colours next to the two kept ones: k-means where only two centres move -> error, colours"""
    n=len(px); best=1e18; out=np.zeros((2,3))
    for st in range(3):
        c=np.zeros((4,3)); c[:2]=keep
        # start: the pixel worst served, then the next one
        for q in range(2):
            bi=0; bd=-1.
            for i in range(0,n,1+st):
                d=1e18
                for k in range(2+q):
                    e=0.
                    for z in range(3): e+=(px[i,z]-c[k,z])**2
                    d=min(d,e)
                if d>bd: bd=d; bi=i
            c[2+q]=px[(bi+st*37)%n]
        for it in range(iters+1):
            s=np.zeros((4,4)); tot=0.
            for i in range(n):
                d=1e18; b=0
                for k in range(4):
                    e=(px[i,0]-c[k,0])**2+(px[i,1]-c[k,1])**2+(px[i,2]-c[k,2])**2
                    if e<d: d=e; b=k
                tot+=d; s[b,3]+=1
                for z in range(3): s[b,z]+=px[i,z]
            if it==iters: break
            for k in range(2,4):
                if s[k,3]>0:
                    for z in range(3): c[k,z]=s[k,z]/s[k,3]
            if it==iters-1:
                for k in range(2,4):
                    for z in range(3): c[k,z]=min(15.,max(0.,np.floor(c[k,z]/17+.5)))*17
        if tot<best: best=tot; out[:]=c[2:]
    return best,out
EDGE=5
@nb.njit(cache=True)
def _edge(px,c):
    """what it costs that the last pixels cannot use colour 0, the border's"""
    t=0.
    for i in range(len(px)-EDGE,len(px)):
        d=np.zeros(4)
        for k in range(4):
            for z in range(3): d[k]+=(px[i,z]-c[k,z])**2
        t+=max(0.,min(d[1],d[2],d[3])-d[0])
    return t*16
@nb.njit(cache=True)
def _solve(a,beam):
    """a: rows x width x 3. Beam search over which registers change on each line"""
    R=a.shape[0]; PA=np.array([[0,1,2,3],[0,2,1,3],[0,3,1,2],[1,2,0,3],[1,3,0,2],[2,3,0,1]])   # kept, kept, new, new
    pal=np.zeros((beam,4,3)); err=np.full(beam,1e18); err[0]=0; hist=np.zeros((R,beam,4,3)); frm=np.zeros((R,beam),np.int64)
    e0,c0=_fit(a[0],np.zeros((2,3)),6); pal[0,2:]=c0; e0,c1=_fit(a[0],c0,6); pal[0,:2]=c1
    for y in range(R):
        ce=np.full(beam*6,1e18); cp=np.zeros((beam*6,4,3))
        for b in range(beam):
            if err[b]>=1e18: continue
            for p in range(6):
                if y==0 and p>0: continue
                k=PA[p]; kp=np.zeros((2,3)); kp[0]=pal[b,k[0]]; kp[1]=pal[b,k[1]]; e,c=_fit(a[y],kp,5); i=b*6+p; ce[i]=err[b]+e; cp[i,k[0]]=kp[0]; cp[i,k[1]]=kp[1]; cp[i,k[2]]=c[0]; cp[i,k[3]]=c[1]; ce[i]+=_edge(a[y],cp[i])
        o=np.argsort(ce)
        for b in range(beam): err[b]=ce[o[b]]; pal[b]=cp[o[b]]; hist[y,b]=pal[b]; frm[y,b]=o[b]//6
    out=np.zeros((R,4,3)); b=0
    for y in range(R-1,-1,-1): out[y]=hist[y,b]; b=frm[y,b]
    return out,err[0]
@nb.njit(cache=True)
def _dither(a,pal,k):
    R,W=a.shape[:2]; o=np.zeros((R,W),np.uint8); er=np.zeros((R+1,W+2,3))
    for y in range(R):
        for x in range(W):
            v=a[y,x]+er[y,x+1]*k; d=1e18; b=0
            for c in range(1 if x>=W-EDGE else 0,4):      # colour 0 is also the border's, which begins a little early
                e=((v-pal[y,c])**2).sum()
                if e<d: d=e; b=c
            o[y,x]=b; q=np.clip(v-pal[y,b],-60,60)
            er[y,x+2]+=q*.4375; er[y+1,x]+=q*.1875; er[y+1,x+1]+=q*.3125; er[y+1,x+2]+=q*.0625
    return o
def stage(name,rgb,dith=.55,beam=10):
    """rgb 256x320 -> file: two planes of 48 bytes a row (16 pixels of margin left), then per line two (register, colour)"""
    a=np.asarray(rgb,float); pal,e=_solve(a,beam); o=_dither(a,pal,dith); f=np.zeros((256,384),np.uint8); f[:,16:336]=o; f[:,15]=o[:,0]; prev=np.full((4,3),-1.); rec=[]
    q=np.round(pal/17).astype(int); w=q[...,0]<<8|q[...,1]<<4|q[...,2]
    for y in range(256):
        ch=[k for k in range(4) if y==0 or w[y,k]!=w[y-1,k]]; 
        if y==0: rec+=[int(w[0,k]) for k in range(4)]; continue
        assert len(ch)<=2; ch=(ch+[k for k in range(4) if k not in ch])[:2]; first=[(np.where(o[y]==k)[0][0] if (o[y]==k).any() else 400) for k in ch]; ch=[c for _,c in sorted(zip(first,ch))]
        rec+=[v for k in ch for v in (k,int(w[y,k]))]
    raw=bits(f&1).tobytes()+bits(f>>1&1).tobytes()+be(rec); (H/f'data/{name}.bin').write_bytes(lz(raw))
    im=pal[np.arange(256)[:,None],o].astype(np.uint8); Image.fromarray(im).save(H/f'art/{name}_stage.png'); print(name,'rms %.1f'%np.sqrt(((im-a)**2).mean()),'packed',(H/f'data/{name}.bin').stat().st_size,'of',len(raw)); return im
def vivid(a,s=1.1): a=np.asarray(a,float); l=a.mean(-1,keepdims=True); return np.clip(l+(a-l)*s,0,255)
# ---- night worlds. Rows of 144 bytes (1152 pixels), a loop of 784
ROW,LOOP=144,784
def key(im): a=np.asarray(im).astype(int); return ~((a[...,0]>150)&(a[...,2]>150)&(a[...,1]<120)),(a[...,0]>150)&(a[...,1]>150)&(a[...,2]<120)
def shrink(m,s):
    h,w=m.shape; W_,H_=int(w*s),int(h*s); return np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((W_,H_),Image.BOX),float)/255
def city():
    m,l=key(load('near')); r=np.where(m.any(1))[0][0]; m,l=m[r:],l[r:]; s=134/m.shape[0]; a,b=shrink(m,s)>.42,shrink(l,s)>.38; h,w=a.shape
    lab,n=ni.label(~a.any(0) if (~a.any(0)).any() else a.sum(0)<14); cuts=[0]+[int(np.where(lab==i)[0].mean()) for i in range(1,n+1)]+[w]; seg=[(a[:,p:q],b[:,p:q]) for p,q in zip(cuts,cuts[1:]) if q-p>8]
    out=[np.concatenate([x[z] for x in seg]+[x[z][:,::-1] for x in seg[::2]+seg[1::2]],1) for z in (0,1)]; print('near',[x[0].shape[1] for x in seg],out[0].shape)
    N=np.zeros((2,134,1152),bool)
    for z in (0,1):
        t=out[z][:134,:LOOP]; t=np.pad(t,((134-t.shape[0],0),(0,LOOP-t.shape[1]))); N[z]=np.tile(t,(1,2))[:,:1152]
    N[0][-2:]=1; N[1]&=N[0]                              # near body, light
    m,_=key(load('far')); r=np.where(m.any(1))[0][0]; m=m[r:]; s=78/m.shape[0]; f=shrink(m,s)>.45; f=np.concatenate([f,f[:,::-1]],1); w=f.shape[1]; w16=w//16*16; f=f[:,:w16]; f=f[-78:]; f[-5:]=1; print('far loop',w16)
    F=np.tile(f,(1,4))[:,:w16+16*24]
    return N,F,w16
def sea(w16=496):
    a=np.asarray(load('sea')).astype(int); r,g,b=(a[...,i] for i in range(3)); near=(r<110)&(g<110)&(b<110); light=(r>150)&(g>150)&(b<120); blue=(b>140)&(r<110); s=134/a.shape[0]
    n,l,f=shrink(near,s)>.45,shrink(light,s)>.45,shrink(blue,s)>.4; W=n.shape[1]; mir=lambda m:np.concatenate([m,m[:,::-1]],1)[:,:LOOP]; n,l,fu=mir(n),mir(l),mir(f)
    p=lambda m:np.pad(m,((0,134-m.shape[0]),(0,LOOP-m.shape[1])),mode='edge'); n,l,fu=p(n),p(l),p(fu); body=n|l; body[-2:]=1; lig=l.copy(); lig[:56]|=fu[:56]&~n[:56]
    hill=np.where(ni.binary_closing(np.pad(f,8),np.ones((1,41)))[8:-8,8:-8]|f,1,0)[-78:]; hill=np.concatenate([hill,hill[:,::-1]],1); q=np.linspace(0,hill.shape[1]-1,w16).astype(int); hill=hill[:,q]>0; hill[-6:]=1
    N=np.stack([np.tile(body,(1,2))[:,:1152],np.tile(lig,(1,2))[:,:1152]]); return N,np.tile(hill,(1,4))[:,:w16+16*24],w16
def day_sky(w=512,h=256):
    s=np.zeros((2,h,w),bool); yy,xx=np.mgrid[:h,:w]; s[:,(xx-250)**2+(yy-36)**2<17**2]=1; rng=np.random.default_rng(4)
    for x,y,k in ((70,30,1),(130,56,.8),(330,24,1),(420,50,.9),(60,120,1),(170,100,.8),(290,130,1),(390,110,.7),(100,190,.8),(240,200,1),(350,185,.9)):
        for dx,dy,r in ((-14,2,7),(-4,-3,10),(8,-1,8),(18,3,5)): s[:,((xx-x-dx*k)**2+((yy-y-dy*k)*1.3)**2<(r*k)**2)&(yy<y+4)]=1
    return s
def stars(seed=5,w=512,h=256):
    rng=np.random.default_rng(seed); s=np.zeros((2,h,w),bool)
    for _ in range(900):
        x,y=rng.integers(w),rng.integers(h); b=rng.random(); s[0,y,x]=1
        if b>.35: s[1,y,x]=1
        if b>.96:
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)): s[0,(y+dy)%h,(x+dx)%w]=1
        if b>.99:
            for d in (2,3): 
                for dx,dy in ((d,0),(-d,0),(0,d),(0,-d)): s[0,(y+dy)%h,(x+dx)%w]=1
    return s
def moon(s,x,y,r=19):
    yy,xx=np.mgrid[:s.shape[1],:s.shape[2]]; d=(xx-x)**2+(yy-y)**2<=r*r; e=(xx-x-9)**2+(yy-y+5)**2<=(r-2)**2; s[:,d]=0; s[:,(d&~e)]=1; s[0,d&e]=0
