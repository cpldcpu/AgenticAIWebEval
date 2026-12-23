"""Healing: picture weights and layer 2 are frozen as NF4, products come from the integer table of the C64; only biases and gains go on learning."""
import sys, time, copy, numpy as np, torch, torch.nn.functional as F
from net import *
import net
src,dst,MIN=sys.argv[1],sys.argv[2],float(sys.argv[3]); torch.set_num_threads(2); torch.manual_seed(3)
c=torch.load(src,weights_only=True); g=G(**c['cfg']); g.load_state_dict(c['g']); g.q=1.; e=E(c['cfg']['zd']); e.load_state_dict(c['e']); d=D(); d.load_state_dict(c['d'])
X=torch.from_numpy(np.load('data/x.npy')); V=X[-640:]; X=X[:-640]
UNIT=128.                                                    # 1.0 brightness = 128 steps
def codes(w): w=w/(w.std(-1,keepdim=True)+1e-8)/2.65; return torch.bucketize(w,(NF4[1:]+NF4[:-1])/2)
P,Q=codes(g.P.detach()),codes(g.Q.detach()); TAB=torch.round(LEV[:,None]*NF4[None]*2.65*UNIT)
print('table: largest product',TAB.abs().max().item(),'| products that round to 0: %.0f %%'%(100*(TAB[1:]==0).float().mean()))
def paint(a):
    """integer sums; the gradient takes the smooth way"""
    smooth=g.paint(a)
    with torch.no_grad():
        i=torch.bucketize(a,(LEV[1:]+LEV[:-1])/2); b=len(a); ar=torch.arange(b)
        o=torch.zeros(b,g.grid**2,g.p**2); A=i[:,:g.n].view(b,g.grid**2,g.per)
        for k in range(16):                                  # one activation level after the other
            m=(A==k).float()
            if k and m.any(): o+=torch.einsum('bgu,gup->bgp',m,TAB[k][P])
        im=torch.zeros(b,2304).index_add_(1,g.idx,o.reshape(b,-1)).view(b,48,48); B_=i[:,g.n:]; q=torch.zeros(b,144)
        for k in range(1,16): q+=(B_==k).float()@TAB[k][Q]
        y=im+F.interpolate(q.view(b,1,12,12),scale_factor=4)[:,0]+torch.round(g.bias*UNIT)
    return smooth+(y/UNIT-smooth).detach()
G2=lambda z:paint(g.hidden(z))
def psnr():
    with torch.no_grad(): r=G2(4*torch.tanh(e(V)[0]/4)).clamp(0,1); return -10*torch.log10((r-V).pow(2).mean()).item()
print('integer sums before healing: %.2f dB'%psnr(),flush=True)
for p in g.parameters(): p.requires_grad_(False)
for p in e.parameters(): p.requires_grad_(False)
T=[g.f1.weight,g.f1.bias,g.b2,g.gain,g.g1,g.bias]; [p.requires_grad_(True) for p in T]
og=torch.optim.Adam(T,2e-4,betas=(.5,.99)); od=torch.optim.Adam(d.parameters(),1e-4,betas=(.5,.99)); t0=time.time(); i=0; B=64
while (el:=(time.time()-t0)/60)<MIN:
    for o in (og,od): o.param_groups[0]['lr']=(2e-4 if o is og else 1e-4)*max(.03,min(1,(1-el/MIN)/.6))
    x=X[torch.randint(len(X),(B,))]; x=x.flip(2) if i%2 else x
    with torch.no_grad(): m=4*torch.tanh(e(x)[0]/4)
    t=torch.rand(B,1)*1.5708; z=torch.cat([m,m*t.cos()+m.roll(1,0)*t.sin()]); y=G2(z); r=y[:B]
    with torch.autocast('cpu',torch.bfloat16): dd=d(torch.cat([x,y.detach(),x+torch.randn_like(x)*.05]),n=B)
    dd=dd.float(); ld=F.relu(1-dd[:B]).mean()+F.relu(1+dd[B:3*B]).mean()+20*(dd[3*B:]-dd[:B]).pow(2).mean(); od.zero_grad(); ld.backward(); od.step()
    with torch.autocast('cpu',torch.bfloat16):
        fo,ff=d(y,True,n=B)
        with torch.no_grad(): _,fx=d(x,True,n=B)
    dx=lambda t:t[:,:,1:]-t[:,:,:-1]; dy=lambda t:t[:,1:]-t[:,:-1]
    l=4*((r-x).abs().mean()+2*((dx(r)-dx(x)).abs().mean()+(dy(r)-dy(x)).abs().mean()))+.4*sum((u[:B].float()-v.float()).abs().mean() for u,v in zip(ff,fx))-.05*fo.float().mean(); og.zero_grad(); l.backward(); og.step(); i+=1
print('integer sums after healing:  %.2f dB, steps %d'%(psnr(),i)); torch.save(dict(g=g.state_dict(),e=e.state_dict(),d=d.state_dict(),cfg=g.cfg,q=1.),dst)
