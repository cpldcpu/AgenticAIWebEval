"""The network that has to fit into a C64: numbers -> 96 -> local patches -> 48 x 48 brightness values."""
import torch, torch.nn as nn, torch.nn.functional as F
def tern(w,q):                                              # -1, 0, +1 per weight, straight-through gradient
    if q<=0: return w
    s=w.abs().mean(-1,keepdim=True)*1.4+1e-8; t=(w/s).round().clamp(-1,1)*s
    return w+q*(t-w).detach()
def pack(w,q,kind):                                         # the patches: t ternary, 2 / 3 / 4 bits symmetric without a zero level (+-1/2, +-3/2 ...), f free
    if q<=0 or kind=='f': return w
    if kind=='t': s=w.std(-1,keepdim=True)*1.22+1e-8; v=(w/s).round().clamp(-1,1)*s
    else: L=2**int(kind); s=w.std(-1,keepdim=True)*{4:.996,8:.586,16:.335}[L]+1e-8; v=((w/s-.5).round().clamp(-L//2,L//2-1)+.5)*s
    return w+q*(v-w).detach()
def quant(w,bits,q):
    if q<=0: return w
    m=2**(bits-1)-1; s=w.abs().amax(-1,keepdim=True)/m+1e-8; return w+q*((w/s).round().clamp(-m,m)*s-w).detach()
NF4=torch.tensor([-1.0,-0.6962,-0.5251,-0.3949,-0.2844,-0.1848,-0.0911,0.0,0.0796,0.1609,0.2461,0.3379,0.4407,0.5626,0.723,1.0])   # from BitNetMCU
LEV=torch.cat([torch.zeros(1),.008*1.35**torch.arange(15.)])     # 16 activation levels, each 35 % above the last: free, because products come from a table
def book(x,lv): i=torch.bucketize(x,(lv[1:]+lv[:-1])/2); return lv[i]
def pack(w,q,kind):
    """patches with a standard deviation of 1: t ternary, 2 bits symmetric, n = NF4, f free"""
    w=w/(w.std(-1,keepdim=True)+1e-8)
    if q<=0 or kind=='f': return w
    if kind=='t': v=(w/1.22).round().clamp(-1,1)*1.22
    elif kind=='2': v=((w/.996-.5).round().clamp(-2,1)+.5)*.996
    else: v=book(w/2.65,NF4)*2.65
    return w+q*(v-w).detach()
def act(a,q):
    if q<=0: return a
    return a+q*(book(a.clamp(0,LEV[-1]),LEV)-a).detach()
class G(nn.Module):
    def __init__(s,zd=32,h=96,per=14,p=16,grid=5,glob=32,kind='n'):
        super().__init__(); s.cfg=dict(zd=zd,h=h,per=per,p=p,grid=grid,glob=glob,kind=kind); s.kind=kind; s.p=p; s.grid=grid; s.per=per; s.glob=glob; n=per*grid*grid; s.n=n
        s.f1=nn.Linear(zd,h); s.f2=nn.Parameter(torch.randn(n+glob,h)); s.b2=nn.Parameter(torch.zeros(n+glob)); s.P=nn.Parameter(torch.randn(grid*grid,per,p*p)); s.Q=nn.Parameter(torch.randn(glob,12*12)); s.bias=nn.Parameter(torch.zeros(48,48)); s.g1=nn.Parameter(torch.full((h,),.1)); s.gain=nn.Parameter(torch.full((n+glob,),.05)); st=(48-p)//(grid-1); s.st=st; s.q=0.; s.leak=0.; s.on=[1,1,1,1]
        s.register_buffer('idx',torch.stack([(torch.arange(p)[:,None]+y*st)*48+torch.arange(p)[None]+x*st for y in range(grid) for x in range(grid)]).reshape(-1))
    def weights(s): return s.f1.weight.numel()+s.f2.numel()+s.P.numel()+s.Q.numel()
    def hidden(s,z):
        R=(lambda x:F.leaky_relu(x,s.leak)) if s.leak>0 else F.relu; h=act(R(s.f1(z))*s.g1.abs(),s.q*s.on[0]); return act(R(F.linear(h,pack(s.f2,s.q*s.on[1],'n' if s.kind!='f' else 'f'),s.b2))*s.gain.abs(),s.q*s.on[2])
    def start(s,X):                                              # the patches begin as snippets of real differences between faces
        r=X[torch.randint(len(X),(s.n+s.glob,))]-X[torch.randint(len(X),(s.n+s.glob,))]; k=s.idx.view(s.grid**2,-1)
        with torch.no_grad():
            s.P.copy_(torch.stack([r[g*s.per+u].flatten()[k[g]] for g in range(s.grid**2) for u in range(s.per)]).view_as(s.P)); s.Q.copy_(F.avg_pool2d(r[s.n:,None],4).flatten(1)); s.P/=s.P.std(-1,keepdim=True)+1e-4; s.Q/=s.Q.std(-1,keepdim=True)+1e-4
    def paint(s,a):
        b=a.shape[0]; P=pack(s.P,s.q*s.on[3],s.kind); Q=pack(s.Q,s.q*s.on[3],s.kind); o=torch.einsum('bgu,gup->bgp',a[:,:s.n].view(b,s.grid**2,s.per),P).reshape(b,-1)
        im=torch.zeros(b,48*48,dtype=a.dtype).index_add_(1,s.idx,o).view(b,48,48); g=(a[:,s.n:]@Q).view(b,1,12,12)
        return im+F.interpolate(g,scale_factor=4,mode='nearest')[:,0]+s.bias
    def forward(s,z): return s.paint(s.hidden(z))
class E(nn.Module):
    def __init__(s,zd=32,c=32):
        super().__init__(); s.b=nn.Sequential(nn.Conv2d(1,c,4,2,1),nn.LeakyReLU(.2),nn.Conv2d(c,2*c,4,2,1),nn.GroupNorm(8,2*c),nn.LeakyReLU(.2),nn.Conv2d(2*c,4*c,4,2,1),nn.GroupNorm(8,4*c),nn.LeakyReLU(.2),nn.Flatten(),nn.Linear(4*c*36,256),nn.LeakyReLU(.2)); s.o=nn.Linear(256,2*zd)
    def forward(s,x): return s.o(s.b(x[:,None])).chunk(2,1)
class D(nn.Module):
    def __init__(s,c=32):
        super().__init__(); s.l=nn.ModuleList([nn.Conv2d(1,c,4,2,1),nn.Conv2d(c,2*c,4,2,1),nn.Conv2d(2*c,4*c,4,2,1),nn.Conv2d(4*c+1,4*c,3,1,1)]); s.o=nn.Linear(4*c*36,1)
    def forward(s,x,feat=False,n=64):
        x=x[:,None]; f=[]
        for i,l in enumerate(s.l):
            if i==3:                                             # how much the faces of one group of n differ from each other
                sd=torch.stack([c.float().std(0).mean() for c in x.split(n)]).repeat_interleave(n)[:x.shape[0],None,None,None]; x=torch.cat([x,sd.expand(-1,1,*x.shape[2:]).to(x.dtype)],1)
            x=F.leaky_relu(l(x),.2); f.append(x)
        o=s.o(x.flatten(1))[:,0]; return (o,f) if feat else o
