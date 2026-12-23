import sys, time, copy, json, numpy as np, torch, torch.nn.functional as F, cv2
from net import *
import c64
from PIL import Image
a=dict(x.split('=') for x in sys.argv[1:]); name=a.get('name','a'); MIN=float(a.get('min','8')); torch.set_num_threads(int(a.get('thr','2'))); torch.manual_seed(int(a.get('seed',0)))
X=np.load(a.get('data','data/x.npy')); X=torch.from_numpy(X); V=X[-640:]; X=X[:-640]; zd=int(a.get('zd',32)); g=G(zd,int(a.get('h',96)),int(a.get('per',14)),int(a.get('p',16)),int(a.get('grid',5)),int(a.get('glob',32)),a.get('kind','n')); e=E(zd); d=D()
if 'load' in a: c=torch.load(a['load'],weights_only=True); g.load_state_dict(c['g']); e.load_state_dict(c['e']); d.load_state_dict(c['d'])
else:
    g.start(X); g.bias.data=X[:4000].mean(0)
    if 'enc' in a: c=torch.load(a['enc'],weights_only=True); e.load_state_dict(c['e']); d.load_state_dict(c['d'])
e=e.to(memory_format=torch.channels_last); d=d.to(memory_format=torch.channels_last); AC=lambda:torch.autocast('cpu',torch.bfloat16)
q=a.get('q','0'); Q0=float(q); g.on=[int(c) for c in a.get('on','1111')]; ema=copy.deepcopy(g); lr=float(a.get('lr','6e-4')); adv=float(a.get('adv','.02')); kl=float(a.get('kl','.0015'))
og=torch.optim.Adam([*g.parameters(),*e.parameters()],lr,betas=(.5,.99)); od=torch.optim.Adam(d.parameters(),lr*float(a.get('dl','1')),betas=(.5,.99)); B=64; t0=time.time(); i=0; log=[]
print('weights',g.weights(),'units',g.n+g.glob,flush=True)
while True:
    el=(time.time()-t0)/60
    if el>MIN: break
    f=min(1,(1-el/MIN)/.3); 
    for o,l in ((og,lr),(od,lr*float(a.get('dl','1')))): o.param_groups[0]['lr']=l*max(.05,f)
    g.q=ema.q=min(1.,Q0*max(0.,el/MIN-float(a.get('q0','.1')))/float(a.get('qr','.3'))) if Q0 else 0.
    g.leak=0. if 'load' in a else max(0.,.2*(1-el/(MIN*.4)))
    x=X[torch.randint(len(X),(B,))]; x=x.flip(2) if i%2 else x
    with AC(): mu,lv=e(x)
    mu,lv=4*torch.tanh(mu.float()/4),lv.float(); z=mu+torch.randn_like(mu)*(lv.clamp(-8,4)/2).exp(); 
    t=torch.rand(B//2,1)*1.5708; m=mu.detach(); zr=torch.cat([m[:B//2]*t.cos()+m[B//2:]*t.sin(),torch.randn(B-B//2,zd)*.85])   # half: on the way from one face to another
    y=g(torch.cat([z,zr])); r,s=y[:B],y[B:]
    warm=min(1.,el/(MIN*.1)) if 'load' not in a else 1.
    if adv:
        with AC(): dd=d(torch.cat([x,y.detach()]+([x+torch.randn_like(x)*.05] if i%4==0 else [])),n=B)
        dd=dd.float(); ld=F.relu(1-dd[:B]).mean()+F.relu(1+dd[B:3*B]).mean()
        if i%4==0: ld=ld+float(a.get('r1','20'))*(dd[3*B:]-dd[:B]).pow(2).mean()          # the critic must not hang on tiny details
        od.zero_grad(); ld.backward(); od.step()
        for p in d.parameters(): p.requires_grad_(False)
        
        with AC():
            fo,ff=d(y,True,n=B)
            with torch.no_grad(): _,fx=d(x,True,n=B)
        fm=sum((u[:B].float()-v.float()).abs().mean() for u,v in zip(ff,fx)); la=-fo.float().mean()
        for p in d.parameters(): p.requires_grad_(True)
    else: fm=la=torch.zeros(())
    # brightness, plus its differences: edges matter more than areas
    dx=lambda t:t[:,:,1:]-t[:,:,:-1]; dy=lambda t:t[:,1:]-t[:,:-1]; rec=(r-x).abs().mean()+2*((dx(r)-dx(x)).abs().mean()+(dy(r)-dy(x)).abs().mean()); K=-.5*(1+lv-mu**2-lv.exp()).sum(1).mean()
    lg=rec*4+kl*min(1.,el/(MIN*.3)+.1)*K+warm*(adv*la+float(a.get('fm','.3'))*fm); og.zero_grad(); lg.backward(); torch.nn.utils.clip_grad_norm_([*g.parameters(),*e.parameters()],3.); og.step()
    with torch.no_grad():
        for p,v in zip(ema.parameters(),g.parameters()): p.lerp_(v,.003 if i>1000 else .02)
    i+=1
    if i%50==0: log.append((i,rec.item(),K.item(),fm.item(),la.item()))
    if i%2000==0: torch.save(dict(g=ema.state_dict(),e=e.state_dict(),d=d.state_dict(),cfg=g.cfg,q=g.q),f'm_{name}.pt')
    if i%1000==0: print(i,round(el,1),'min rec %.4f kl %.1f fm %.3f adv %.2f'%tuple(np.mean([l[1:] for l in log[-20:]],0)),'q',round(g.q,2),flush=True)
torch.save(dict(g=ema.state_dict(),e=e.state_dict(),d=d.state_dict(),cfg=g.cfg,q=g.q),f'm_{name}.pt'); print('steps',i)
with torch.no_grad(): r=ema(4*torch.tanh(e(V)[0]/4)).clamp(0,1); print('RESULT',name,'units',ema.n+ema.glob,'weights',ema.weights(),'validation error %.4f  PSNR %.2f dB'%((r-V).abs().mean(),-10*torch.log10((r-V).pow(2).mean())),flush=True)
with torch.no_grad():
    x=X[:12]; m=4*torch.tanh(e(x)[0]/4); r=ema(m).numpy(); torch.manual_seed(5); sp=ema(torch.randn(24,zd)*.8).numpy(); t=torch.linspace(0,1.5708,12)[:,None]; w=ema(m[5:6]*t.cos()+m[11:12]*t.sin()).numpy()
im=lambda v:np.concatenate([c64.show(t,'sepia5') for t in v],1)
Image.fromarray(np.concatenate([im(x.numpy()),im(r),im(sp[:12]),im(sp[12:]),im(w)],0)).resize((1536,640),Image.BOX).save(f's_{name}.png')
