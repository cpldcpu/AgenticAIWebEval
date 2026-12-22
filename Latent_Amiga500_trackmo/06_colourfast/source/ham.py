"""HAM6 encoder with its own 15 base colours on every raster line (colour 0 stays), and with held regions:
inside region k a line starts from base colour k and then only green is modified, so red and blue of the
whole region stay in one colour register and the Copper can animate them. Needs numpy, numba."""
import numpy as np
from numba import njit,prange
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
W=np.array([.30,.50,.20])                       # weights of the squared channel errors
def target(rgb,dith=.55):
    """0..255 picture -> 0..15 floats with a little ordered dither"""
    a=np.asarray(rgb,float)/17; h,w=a.shape[:2]; b=np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
    return np.clip(a+b[...,None]*dith,0,15)
@njit(cache=True)
def _line(T,R,pal,npal,w,B):
    """beam search over one line. T: targets, R: region per pixel, pal: 16x3, npal: bases free pixels may use"""
    n=T.shape[0]; bc=np.zeros((B,3)); be=np.full(B,1e18); be[0]=0; bc[0]=pal[0]; nb=1
    back=np.zeros((n,B),np.int16); op=np.zeros((n,B),np.uint8)
    M=16+3*B; cc=np.zeros((M,3)); ce=np.zeros(M); cb=np.zeros(M,np.int16); co=np.zeros(M,np.uint8)
    for x in range(n):
        t=T[x]; m=0; r=R[x]; prev=R[x-1] if x else -1
        if r>0:
            if r!=prev:                          # enter: the region's base colour
                k=0
                for i in range(nb):
                    if be[i]<be[k]: k=i
                cc[0]=pal[r]; ce[0]=be[k]; cb[0]=k; co[0]=r; m=1
            else:
                g=min(15.,max(0.,np.floor(t[1]+.5))); k=0
                for i in range(nb):
                    if be[i]<be[k]: k=i
                cc[0]=bc[k]; cc[0,1]=g; ce[0]=be[k]; cb[0]=k; co[0]=0x30|int(g); m=1
        else:
            k=0
            for i in range(nb):
                if be[i]<be[k]: k=i
            for p in range(16):
                if npal[p]:
                    e=0.
                    for c in range(3): e+=w[c]*(pal[p,c]-t[c])**2
                    cc[m]=pal[p]; ce[m]=be[k]+e; cb[m]=k; co[m]=p; m+=1
            if prev<=0:
                for i in range(nb):
                    for c in range(3):
                        v=np.floor(t[c]+.5); v=min(15.,max(0.,v)); e=0.
                        for d in range(3): e+=w[d]*((v if d==c else bc[i,d])-t[d])**2
                        cc[m]=bc[i]; cc[m,c]=v; ce[m]=be[i]+e; cb[m]=i; co[m]=(0x20 if c==0 else 0x30 if c==1 else 0x10)|int(v); m+=1
        o=np.argsort(ce[:m]); nn=0; nc=np.zeros((B,3)); ne=np.zeros(B)
        for j in o:
            dup=False
            for i in range(nn):
                if nc[i,0]==cc[j,0] and nc[i,1]==cc[j,1] and nc[i,2]==cc[j,2]: dup=True; break
            if dup: continue
            nc[nn]=cc[j]; ne[nn]=ce[j]; back[x,nn]=cb[j]; op[x,nn]=co[j]; nn+=1
            if nn==B: break
        nb=nn; bc[:nn]=nc[:nn]; be[:nn]=ne[:nn]
    out=np.zeros(n,np.uint8); k=0
    for x in range(n-1,-1,-1): out[x]=op[x,k]; k=back[x,k]
    return out,be[0]
@njit(cache=True)
def _show(out,pal):
    n=len(out); c=pal[0].copy(); r=np.zeros((n,3))
    for x in range(n):
        o=out[x]; h=o>>4; v=o&15
        if h==0: c=pal[v].copy()
        elif h==1: c[2]=v
        elif h==2: c[0]=v
        else: c[1]=v
        r[x]=c
    return r
@njit(cache=True)
def _pal(T,wt,k,w,seed):
    """weighted k-means of one line"""
    np.random.seed(seed); n=T.shape[0]; P=np.zeros((k,3)); d=np.full(n,1e9)
    i=np.argmax(wt)
    for j in range(k):
        P[j]=T[i]; b=-1.
        for x in range(n):
            e=0.
            for c in range(3): e+=w[c]*(T[x,c]-P[j,c])**2
            if e<d[x]: d[x]=e
            if d[x]*wt[x]>b: b=d[x]*wt[x]; i=x
    for _ in range(8):
        S=np.zeros((k,3)); N=np.zeros(k)
        for x in range(n):
            b=1e18; q=0
            for j in range(k):
                e=0.
                for c in range(3): e+=w[c]*(T[x,c]-P[j,c])**2
                if e<b: b=e; q=j
            S[q]+=T[x]*wt[x]; N[q]+=wt[x]
        for j in range(k):
            if N[j]>0: P[j]=S[j]/N[j]
    return P
@njit(parallel=True,cache=True)
def _encode(T,R,slots,fixed,w,B,rounds):
    h,n=T.shape[:2]; out=np.zeros((h,n),np.uint8); pals=np.zeros((h,16,3)); err=np.zeros(h); show=np.zeros((h,n,3)); k=len(slots)
    for y in prange(h):
        t=T[y]; free=R[y]==0; wt=np.full(n,.04)
        for x in range(1,n):
            if not free[x]: wt[x]=0; continue
            a=np.sort(np.abs(t[x]-t[x-1])); wt[x]+=a[1]+.5*a[0]        # changes of two channels need a base colour
            if not free[x-1]: wt[x]+=6
        wt[0]=8. if free[0] else 0.
        best=1e18; w2=wt.copy()
        for it in range(rounds):
            pal=fixed[y].copy(); npal=np.zeros(16,np.bool_); npal[0]=True
            if free.any() and k:
                P=_pal(t,w2+1e-6*free,k,w,it+1)
                for j in range(k): pal[slots[j]]=np.minimum(15.,np.maximum(0.,np.floor(P[j]+.5))); npal[slots[j]]=True
            o,e=_line(t,R[y],pal,npal,w,B)
            s=_show(o,pal)
            if e<best: best=e; out[y]=o; pals[y]=pal; show[y]=s; err[y]=e
            for x in range(n):                   # where it went wrong counts more next time
                if free[x]: w2[x]+=w[0]*(s[x,0]-t[x,0])**2+w[1]*(s[x,1]-t[x,1])**2+w[2]*(s[x,2]-t[x,2])**2
    return out,pals,show,err
def encode(rgb,regions=None,slots=range(1,16),fixed=None,dith=.55,beam=24,rounds=5):
    """-> op bytes (h,w), palettes (h,16) as 12-bit words, preview (h,w,3) 0..255, rms error in 1/15"""
    T=target(rgb,dith); h,w=T.shape[:2]
    R=np.zeros((h,w),np.int64) if regions is None else regions.astype(np.int64)
    F=np.zeros((h,16,3)) if fixed is None else np.broadcast_to(np.asarray(fixed,float),(h,16,3)).copy()
    o,p,s,e=_encode(T,R,np.array(list(slots),np.int64),F,W,beam,rounds)
    P=p.astype(int); f=R==0
    return o,(P[...,0]<<8|P[...,1]<<4|P[...,2]).astype(np.uint16),(s*17).astype(np.uint8),float(np.sqrt((((s*17-np.asarray(rgb,float))[f])**2).mean()))
def planar(ix,planes=6):
    return b''.join(np.packbits((ix>>p)&1,axis=1).tobytes() for p in range(planes))
