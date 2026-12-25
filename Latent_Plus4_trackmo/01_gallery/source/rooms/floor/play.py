"""Mosaic rotator, the plan. A frame needs only K different lines: cuts through a repeating tile at one slope.
Stored line (j,k): from the point (0,k/K) of the tile in direction j, 408 dots long. A screen line at point p of the tile is
stored line k from dot x0 on: p = (0,k) + x0 * direction (whole tiles do not matter)."""
import numpy as np
N=152; LEN=408; NF=532
class V: pass
def setup(NJ=48,K=20):
    g=V(); g.NJ,g.K=NJ,K; g.phi=(np.arange(NJ)+.5)/NJ*np.pi/4; g.sz=size(g.phi); g.c,g.s=np.cos(g.phi),np.sin(g.phi); g.P=g.sz/g.c; return g
def size(phi): return 79*(36/79)**np.clip(phi/(np.pi/4),0,1)              # the zoom hangs on the angle: tile of 79 dots straight, 36 dots at 45 degrees
def tile(u,v):
    """codes; same under all mirrors and quarter turns. 0 ground, 1 dark, 2 terracotta, 3 colour of the line"""
    u,v=np.broadcast_arrays(u,v); u=np.abs((u+.5)%1-.5); v=np.abs((v+.5)%1-.5); a,b=np.maximum(u,v),np.minimum(u,v); r=np.hypot(u,v)     # 0..0.5
    q=np.hypot(.5-u,.5-v); o=np.zeros(u.shape,np.uint8)
    star=np.minimum(a,(a+b)/np.sqrt(2)); s8=np.minimum(np.maximum(u,v),(u+v)/np.sqrt(2))              # eight-pointed star: square or turned square
    o[s8<.315]=1; o[s8<.27]=3; o[s8<.17]=0; o[s8<.125]=2; o[r<.05]=0
    o[q<.20]=1; o[q<.155]=2; o[q<.08]=0
    band=(a>.455)&(q>=.20); o[band]=1
    return o
def store(g):
    x=(np.arange(LEN//2)*2+1.)[None,None,:]; best=np.zeros((4,g.NJ,g.K,LEN//2),np.int16)
    for dx in (-.6,0,.6):
        for dk in (-.25,.25):
            t=(x+dx)/g.sz[:,None,None]; u=t*g.c[:,None,None]; v=(np.arange(g.K)[None,:,None]+dk+.5)/g.K+t*g.s[:,None,None]; o=tile(u,v)
            for q in range(4): best[q]+=o==q
    return best.argmax(0).astype(np.uint8)
def path(t):
    w=2*np.pi*t/NF; th=4*np.pi*(t/NF)+.30*np.sin(2*w)+.35*np.sin(w); return th,(1.5*np.sin(w),1.5*np.cos(w)+.3*np.sin(3*w))    # angle, the tile's point in the middle
def params(g,t):
    """angle number; x0 (8.8 dots) and k (65536 = a tile) of the line above the window; their steps; the wrap: limit of x0's high byte, what x0 and k get"""
    th,C=path(t); q=int(np.floor(th/(np.pi/2))); f=th-q*np.pi/2; C=np.array(C)
    for _ in range(q%4): C=np.array([C[1],-C[0]])
    m=1
    if f>np.pi/4: f=np.pi/2-f; C=C[::-1]; m=-1
    j=min(g.NJ-1,int(f/(np.pi/4)*g.NJ)); S=size(f); e=m*np.array([-np.sin(f),np.cos(f)])/S; d=np.array([g.c[j],g.s[j]])/g.sz[j]
    p=C-160*d-(N/2+.5)*e; P,tn=g.P[j],g.s[j]/g.c[j]
    dx=e[0]*P; dk=e[1]-dx*d[1]; x0=(p[0]%1)*P; k0=p[1]-x0*d[1]
    r=lambda v:int(np.floor(v*256+.5)); z=-1 if dx>0 else 1
    return j,r(x0),r(k0*256)&65535,r(dx)&65535,r(dk*64)*4&65535,(r(P)>>8)+1,z*r(P)&65535,-z*r(tn*256)&65535
def lines(g,t):
    j,x,k,dx,dk,lim,W,J=params(g,t); X,Kk=[],[]
    for y in range(N):
        x=(x+dx)&65535
        if x>>8>=lim: x=(x+W)&65535; k=(k+J)&65535
        k=(k+dk)&65535; X.append(x>>8); Kk.append((k>>8)*g.K>>8)
    return j,np.array(X),np.array(Kk)
i=np.arange(256); b=np.exp(-((i-124)/34.)**2)                            # light: a bright band that wanders up and down; index = N - line + phase
di=np.array([-.25,.25])[i&1]
C15=np.clip(np.round(5.0+2.2*b+di),0,7).astype(int)*16+8; C16=np.clip(np.round(2.6+2.4*b+di),0,7).astype(int)*16+13
LP=np.round(47.5+47.5*np.sin(2*np.pi*i/256)).astype(int)
CD=np.full(40,1*16+2); CT=4*16+2+np.zeros(40,int)                        # dark, terracotta: one colour for each cell column
def codes(g,L,t,ph):
    j,X,k=lines(g,t%NF); im=np.zeros((N,320),np.uint8)
    for y in range(N):
        l=np.repeat(L[j,k[y]],2)[X[y]:X[y]+320]; c=N-y+ph
        im[y]=np.choose(l,[C15[c],np.repeat(CD,8),np.repeat(CT,8),C16[c]])
    return im
