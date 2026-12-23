"""The network as the 6502 sees it: only integers. fwd() is the reference that the C64 has to match number by number."""
import sys, numpy as np, torch
from net import *
U=176                                                        # brightness 1.0. Levels above 12 do not occur: their products are clipped to a byte with offset 128
c=torch.load(sys.argv[1] if len(sys.argv)>1 and sys.argv[1].endswith(".pt") else 'm_n2.pt',weights_only=True); g=G(**c['cfg']); g.load_state_dict(c['g']); g.q=1.; e=E(c['cfg']['zd']); e.load_state_dict(c['e'])
N=lambda t:t.detach().numpy().astype(np.float64)
def code(w): w=w/(w.std(-1,keepdim=True)+1e-8)/2.65; return torch.bucketize(w,(NF4[1:]+NF4[:-1])/2).numpy()
P,Q,W2=code(g.P.detach()),code(g.Q.detach()),code(g.f2.detach()); lev=N(LEV); nf=N(NF4)
T=np.round(lev[:,None]*nf[None]*2.65*U).clip(-127,127).astype(int)
# layer 1: z in 1/32, weights one byte, each row with its own scale (it disappears in the logarithm)
w1=N(g.f1.weight); s1=127/abs(w1).max(1); W1=np.round(w1*s1[:,None]).astype(int); SH=8; b1=np.round(N(g.f1.bias)*s1*32/SH).astype(int); g1=N(g.g1.abs())/(s1*32)*SH
SQ=np.floor(np.arange(-256,256)**2/(4*SH)+.5).astype(int)     # products from squares: a*b/8 = SQ[a+b]-SQ[a-b]
b2=np.round(N(g.b2)*U).astype(int); g2=N(g.gain.abs())/U
STEP=np.log(1.35)/16                                         # logarithm in 1/16 of a level
def logs(v): return np.log(np.maximum(v,1e-9))/STEP
# one table for 1-255; larger numbers are shifted right by 4 or 8 first
LOGL=np.concatenate([[0],np.round(logs(np.arange(1,256)+.0))]).astype(int); L16=int(round(logs(16)+logs(1.03)))
G1=np.round(logs(g1/lev[1])).astype(int); G2=np.round(logs(g2/lev[1])).astype(int)
def level(v,G):
    """v integer -> activation level 0-15: a sum of two logarithms and a table"""
    v=np.asarray(v); L=np.where(v<256,LOGL[np.clip(v,0,255)],np.where(v<4096,LOGL[np.clip(v>>4,0,255)]+L16,LOGL[np.clip(v>>8,0,255)]+2*L16))+G; return np.where(v<=0,0,LVT[np.clip(L+OFF,0,255)])
OFF=38; x=lev[1]*np.exp((np.arange(256)-OFF)*STEP); LVT=np.searchsorted((lev[1:]+lev[:-1])/2,x,side='right'); LVT[255]=15   # everything above is 15 as well
bias=np.round(N(g.bias)*U).astype(int); idx=N(g.idx).astype(int).reshape(25,256)
def fwd(z):
    """z: 32 integers in 1/32. Returns everything in between as well"""
    u=(SQ[W1+z+256]-SQ[W1-z+256]).sum(1)+b1; h=level(u,G1); a2=(T[h][:,W2.T] if False else np.array([T[h[j]][W2[:,j]] for j in range(96)])).sum(0)+b2; a=level(a2,G2)
    im=bias.ravel().copy()
    for i in range(175):
        if a[i]: im[idx[i//7]]+=T[a[i]][P[i//7,i%7]]
    q=np.zeros(144,int)
    for i in range(32):
        if a[175+i]: q+=T[a[175+i]][Q[i]]
    return dict(u=u,h=h,a2=a2,a=a,im=im,q=q,out=(im.reshape(48,48)+q.reshape(12,12).repeat(4,0).repeat(4,1)))
if __name__=='__main__':
    X=np.load('data/x.npy',mmap_mode='r')[-300:].copy(); 
    with torch.no_grad(): m=4*torch.tanh(e(torch.from_numpy(X))[0]/4); ref=g(m).clamp(0,1).numpy(); hr=g.hidden(m)
    zi=np.clip(np.round(m.numpy()*32),-128,127).astype(int); R=[fwd(z) for z in zi]; O=np.stack([r['out'] for r in R])
    ps=lambda a,b:-10*np.log10(((a-b)**2).mean())
    print('against the photo: float network %.2f dB, integers %.2f dB | integers against float network %.2f dB'%(ps(ref,X),ps(np.clip(O/U,0,1),X),ps(np.clip(O/U,0,1),ref)))
    print('u',min(r['u'].min() for r in R),max(r['u'].max() for r in R),'| layer 2 sums',min(r['a2'].min() for r in R),max(r['a2'].max() for r in R),'| picture sum',O.min(),O.max(),'| G1',G1.min(),G1.max(),'G2',G2.min(),G2.max(),'LOG',LOGL.max(),L16)
    H=np.stack([r['h'] for r in R]); A=np.stack([r['a'] for r in R]); print('active: layer 1 %.0f of 96, patches %.0f of 175, coarse %.0f of 32'%((H>0).sum(1).mean(),(A[:,:175]>0).sum(1).mean(),(A[:,175:]>0).sum(1).mean()),'| level histogram',np.bincount(A.ravel(),minlength=16))
    d=abs(A[1:]-A[:-1]); print('from one face to the next: patches that change %.0f, coarse %.0f, layer 1 %.0f'%((d[:,:175]>0).sum(1).mean(),(d[:,175:]>0).sum(1).mean(),(abs(H[1:]-H[:-1])>0).sum(1).mean()))
