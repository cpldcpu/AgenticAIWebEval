"""Training on the PC. train.py name seed starts steps rate   (the paintings are in img/name.jpg; "latent" draws itself)
The network as the 68030 computes it. x: 128 columns, y: 96 rows (2 x 2 pixels). Five terms. All in units of the machine:
phi 0..255 (wraps), out: luminance 0..127 and chroma 0..63 per term sum (half scale), palette 4 x 2 colours."""
import torch, numpy as np, sys, time; from PIL import Image, ImageDraw, ImageFont
dev='cuda'; W,H=128,96; J=5
CROP=dict(mona=(.235,.075,.52),pearl=(.12,.13,.74),wave=(.0,.0,.82),night=(.0,.0,.97),gogh=(.15,.1,.7),wander=(.14,.12,.75),scream=(.12,.22,.78),kiss=(.28,.06,.5))
def load(n):
    if n=='latent':
        im=Image.new('RGB',(W*8,H*8),(12,8,30)); d=ImageDraw.Draw(im); f=ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf',290)
        for r,t in enumerate(('LAT','ENT')):
            b=d.textbbox((0,0),t,font=f); m=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(m).text((-b[0],-b[1]),t,font=f,fill=255); m=m.resize((900,340)); im.paste((255,190,80) if r==0 else (240,90,70),(62,28+r*372),m)
        return im.resize((W,H),Image.LANCZOS)
    im=Image.open(f'img/{n}.jpg').convert('RGB'); w,h=im.size; x,y,c=CROP[n]; q=c*w*H/W; assert y*h+q<=h+2,(n,y*h+q,h); return im.crop((int(x*w),int(y*h),int((x+c)*w),int(y*h+q))).resize((W,H),Image.LANCZOS)
class R(torch.autograd.Function):
    @staticmethod
    def forward(c,x): return x.round()
    @staticmethod
    def backward(c,g): return g
def lin(p,n,step):                      # control points every `step`, linear between
    i=torch.arange(n,device=dev); a=i//step; f=(i%step)/step; return p[...,a]*(1-f)+p[...,a+1]*f
class Net(torch.nn.Module):
    def __init__(s,B,T,KO=16,sx=4,sy=4):
        super().__init__(); P=torch.nn.Parameter; s.sx,s.sy,s.KO=sx,sy,KO; kx,ky=W//sx+1,H//sy+1
        r=lambda *a:torch.randn(*a,device=dev)
        s.fx=P(r(B,J,1)*90*torch.linspace(0,1,kx,device=dev)+torch.rand(B,J,1,device=dev)*256+8*r(B,J,kx)); s.fy=P(r(B,J,1)*90*torch.linspace(0,1,ky,device=dev)+8*r(B,J,ky))
        o=r(B,2,J,KO)*6; o[:,0]+=64/J; o[:,1]+=32/J; s.o=P(o)
        q=torch.stack([torch.quantile(T.flatten(2),v,dim=2) for v in(.02,.35,.7,.98)],1)          # B,4,3
        s.pal=P(torch.stack([q*255+20*r(B,4,3),q*255+20*r(B,4,3)],2))
    def forward(s,quant,breath=3.):
        q=R.apply if quant else (lambda x:x)
        fx,fy=q(lin(q(s.fx),W,s.sx)),q(lin(q(s.fy),H,s.sy)); u=(fx[:,:,None,:]+fy[:,:,:,None]+breath)       # B,J,H,W
        o=q(s.o); B=len(o); st=256//s.KO; i=torch.arange(256,device=dev); a=i//st; f=(i%st)/st; tab=q(o[...,a]*(1-f)+o[...,(a+1)%s.KO]*f)       # B,2,J,256
        k=u.floor(); g=u-k; k=k.long()%256; k=k.reshape(B,1,J,-1).expand(B,2,J,H*W); z=torch.gather(tab,3,k)*(1-g.reshape(B,1,J,-1))+torch.gather(tab,3,(k+1)%256)*g.reshape(B,1,J,-1)
        z=z.sum(2).reshape(B,2,H,W); lc=z
        L=((z[:,0]-16)/96*3.0).clamp(0,2.906); C=(z[:,1]/64).clamp(0,.875); p=q(s.pal).clamp(0,255)
        n=L.floor(); t=(L-n)[:,None]; n=n.long(); C=C[:,None]
        def at(m,c): return torch.gather(p[:,:,c].transpose(1,2),2,m.reshape(B,1,-1).expand(B,3,H*W)).reshape(B,3,H,W)
        rgb=(at(n,0)*(1-t)+at(n+1,0)*t)*(1-C)+(at(n,1)*(1-t)+at(n+1,1)*t)*C
        return rgb/255,lc
def train(T,wt=None,R0=8,steps=4000,rate=0.,seed=0,KO=16,sx=4,sy=4,lr=1.):
    torch.manual_seed(seed); N=len(T); T=T.repeat_interleave(R0,0); m=Net(N*R0,T,KO,sx,sy)
    G=torch.arange(N,device=dev)*0
    op=torch.optim.Adam([dict(params=[m.fx,m.fy],lr=2.*lr),dict(params=[m.o],lr=.8*lr),dict(params=[m.pal],lr=2.*lr)]); sch=torch.optim.lr_scheduler.OneCycleLR(op,[2.*lr,.8*lr,2.*lr],steps,pct_start=.1)
    ww=1 if wt is None else wt.repeat_interleave(R0,0)
    def loss(q,br=3.):
        P,lc=m(q,br); e=((P-T)**2)*ww; d=((P[...,1:]-P[...,:-1]-T[...,1:]+T[...,:-1])**2).mean((1,2,3))+((P[:,:,1:]-P[:,:,:-1]-T[:,:,1:]+T[:,:,:-1])**2).mean((1,2,3))
        pen=((lc[:,0]-14).clamp(max=0)**2+(lc[:,0]-113).clamp(min=0)**2).mean((1,2))/2000+((lc[:,1]-3).clamp(max=0)**2+(lc[:,1]-60).clamp(min=0)**2).mean((1,2))/500+sum((v.diff(dim=-1).abs()-110).clamp(min=0).sum((1,2)) for v in (m.fx,m.fy))/1000+((m.pal[:,0,0]-28).clamp(min=0)**2).mean(1)/20000
        l=lc[:,0].flatten(1); pen=pen+3e-4*((l.amax(1)-118).clamp(min=0)+(-1-l.amin(1)).clamp(min=0))      # nothing may wrap round, whatever the breath does
        return P,e.mean((1,2,3)),d,pen
    for i in range(steps):
        op.zero_grad(set_to_none=True); P,e,d,pen=loss(i>steps*.5,torch.randint(0,7,(len(T),J,1,1),device=dev).float()); rt=0
        if rate: rt=rate*(torch.log2(1+m.fx.diff().abs()).sum((1,2))+torch.log2(1+m.fy.diff().abs()).sum((1,2))+torch.log2(1+m.o.diff(dim=3).abs()).sum((1,2,3)))
        (e+.5*d+pen+rt).sum().backward(); op.step(); sch.step()
    with torch.no_grad(): P,e,d,pen=loss(True); x=torch.stack([loss(True,float(k))[3] for k in range(7)]).amax(0); s=(e+.5*d+pen+x).reshape(N,R0); b=s.argmin(1)+torch.arange(N,device=dev)*R0
    return P[b],e[b],{k:getattr(m,k).detach()[b].round().int().cpu().numpy() for k in('fx','fy','o','pal')}
EYE=dict(mona=(.47,.52,.24,.38),pearl=(.42,.5,.22,.35),gogh=(.47,.5,.25,.35),wander=(.5,.7,.12,.35),wave=(.45,.4,.3,.35),night=(.5,.45,.6,.6),scream=(.5,.5,.3,.3),kiss=(.5,.5,.5,.5),latent=(.5,.5,9,9))
def weight(L):
    y,x=torch.meshgrid((torch.arange(H,device=dev)+.5)/H,(torch.arange(W,device=dev)+.5)/W,indexing='ij'); r=[]
    for n in L: a,b,c,d=EYE[n]; w=.45+1.6*torch.exp(-((x-a)/c)**2-((y-b)/d)**2); r.append((w/w.mean())[None])
    return torch.stack(r)
def tens(L): return torch.stack([torch.tensor(np.asarray(load(n)),dtype=torch.float32) for n in L]).permute(0,3,1,2).to(dev)/255
def sheet(rows,f,z=2):
    im=torch.cat([torch.cat(list(r),2) for r in rows],1).clamp(0,1); im=Image.fromarray((im.permute(1,2,0).cpu().numpy()*255).astype('uint8')); im.resize((im.width*z,im.height*z),Image.BICUBIC).save(f)
if __name__ == '__main__':
    import pickle
    n,sd=sys.argv[1],int(sys.argv[2]); R0=int(sys.argv[3]); st=int(sys.argv[4]); rate=float(sys.argv[5]); T=tens([n]); P,e,p=train(T,weight([n]),R0=R0,steps=st,rate=rate,seed=sd)
    db=float(-10*torch.log10(e[0])); d=np.concatenate([np.diff(p[k][0]).ravel() for k in('fx','fy','o')]); _,c=np.unique(d,return_counts=True); q=c/c.sum()
    print(n,sd,round(db,2),int(-(q*np.log2(q)).sum()*len(d)/8),flush=True); pickle.dump((db,p),open(f'w_{n}_{sd}.pkl','wb')); sheet([torch.cat([T,P])],f'w_{n}_{sd}.png',3)
