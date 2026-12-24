# pictures -> two sets of 4 bitplanes and a palette for all pairs -> data/*.bin, and previews of what the screen will show
import numpy as np,os,sys
from PIL import Image
from scipy import ndimage as N
D=os.path.dirname(os.path.abspath(__file__))+'/'; W,H=640,232; rng=np.random.default_rng(5)
try: from numba import njit
except ImportError: njit=lambda f:f
@njit
def diffuse(v,c,amp,noise):                                    # error diffusion in vector space: v (h,w,k), c (n,k)
    h,w,k=v.shape; v=v.copy(); o=np.zeros((h,w),np.uint8)
    for y in range(h):
        s=1 if y&1==0 else -1
        for i in range(w):
            x=i if s>0 else w-1-i; b=0; bd=1e18
            for n in range(c.shape[0]):
                d=0.
                for q in range(k): e=v[y,x,q]-c[n,q]; d+=e*e
                d=d**.5+noise[y,x]*amp*((n*7)%5)*.25
                if d<bd: bd=d; b=n
            o[y,x]=b
            for q in range(k):
                e=(v[y,x,q]-c[b,q])*.96
                if 0<=x+s<w: v[y,x+s,q]+=e*7/16
                if y+1<h:
                    if 0<=x-s<w: v[y+1,x-s,q]+=e*3/16
                    v[y+1,x,q]+=e*5/16
                    if 0<=x+s<w: v[y+1,x+s,q]+=e/16
    return o
def kmeans(v,n,it=40):
    v=v.reshape(-1,v.shape[-1]); s=v[rng.choice(len(v),20000)]; c=[s[0]]
    for _ in range(n-1): d=np.min([((s-q)**2).sum(1) for q in c],0); c.append(s[rng.choice(len(s),p=d/d.sum())])
    c=np.array(c)
    for _ in range(it):
        a=((s[:,None]-c[None])**2).sum(2).argmin(1)
        for i in range(n):
            if (a==i).any(): c[i]=s[a==i].mean(0)
    return c
def load(n,mode='RGB',w=W): return np.asarray(Image.open(D+f'art/codex/{n}.png').convert(mode).resize((w,H),Image.LANCZOS)).astype(float)
def planes(i,n=4): return [np.packbits((i>>k&1).astype(np.uint8),axis=1) for k in range(n)]
def save(name,i,inter=False,n=4):
    p=planes(i,n); d=np.stack(p,1).tobytes() if inter else b''.join(q.tobytes() for q in p); open(D+f'data/{name}.bin','wb').write(d); print(name,i.shape,len(d))
def pal(f):                                                    # f(a,b) -> rgb arrays
    a=np.array([sum((i>>(2*k)&1)<<k for k in range(4)) for i in range(256)]); b=np.array([sum((i>>(2*k+1)&1)<<k for k in range(4)) for i in range(256)])
    p=np.clip(f(a,b),0,255).round().astype(int); return p
def words(p): return [w for r,g,b in p for w in ((r>>4)<<8|(g>>4)<<4|b>>4,(r&15)<<8|(g&15)<<4|b&15)]
def show(name,p,a,b):
    i=sum((((a>>k)&1).astype(int)<<(2*k))|(((b>>k)&1).astype(int)<<(2*k+1)) for k in range(4)); Image.fromarray(np.repeat(p[i].astype('u1'),2,0)).save(D+f'../check/pre_{name}.png')
pals={}
# ---- carved pictures under a lamp: 16 directions of the surface (with how golden it is) x 16 lights
from PIL import ImageDraw,ImageFont
SS=4                                                           # text is drawn four times larger: 320 x 232 square pixels -> 1280 x 928
def text(lines,bevel=5.5):                                     # (text, size, x centre, y of the baseline, height) -> heights 0..1, rounded edges
    h=np.zeros((H*SS,320*SS))
    for t,size,x,y,top in lines:
        im=Image.new('L',(320*SS,H*SS)); f=ImageFont.truetype('COPRGTB.TTF',int(size*SS)); ImageDraw.Draw(im).text((x*SS,y*SS),t,255,f,anchor='ms'); a=np.asarray(im)>127
        d=N.distance_transform_edt(a)/SS; e=np.clip(d/min(bevel,size*.11),0,1); h=np.maximum(h,(a*(.35+.65*np.sqrt(1-(1-e)**2)))*top)
    return h
def slab(h,rim=1.):                                            # a stone plate with a groove around it
    y,x=np.mgrid[0:H*SS,0:320*SS]/SS; e=np.minimum.reduce([x,y,320-x,H-y]); g=np.exp(-((e-9)/1.6)**2)*.05; return np.maximum(h,0)+.055*np.clip((e-1)/4,0,1)-g*rim
def fit(h): return np.asarray(Image.fromarray(h.astype(np.float32)).resize((W,H),Image.BOX)).astype(float)
def pic(n,box=None):                                           # a height map, scaled into a box of the 320 x 232 square pixels
    im=Image.open(D+f'art/codex/{n}.png').convert('L'); x0,y0,x1,y1=box or (0,0,320,H); o=np.zeros((H*SS,320*SS)); o[y0*SS:y1*SS,x0*SS:x1*SS]=np.asarray(im.resize(((x1-x0)*SS,(y1-y0)*SS),Image.LANCZOS))/255.; return o
CREDITS=[[('CODE AND MUSIC',22,160,52,.8),('CLAUDE',58,160,122,1),('OPUS 5.6',44,160,186,1)],[('PICTURES',24,160,60,.8),('GPT',72,160,136,1),('IMAGE',50,160,196,1)],
         [('THANKS TO',22,160,44,.8),('SANITY',36,160,96,1),('BLUEBERRY',36,160,146,1),('BARTMAN',36,160,196,1)],[('D. HOFFMANN',30,160,56,1),('V. BARTHELMANN',26,160,100,1),('F. WILLE',30,160,146,1),('LATENT 2026',24,160,202,.8)]]
def heights(): return dict(logo=slab(pic('logo1',(6,4,314,228))*.95,.0),relief=slab(np.maximum(pic('relief',(48,2,272,176)),text([('KHEPRI',48,160,219,.95)],7)),1),**{f'cred{i+1}':slab(text(c)) for i,c in enumerate(CREDITS)})
# The Copper changes the lights down the screen. There are black and 15 others, and each is replaced every 30 lines of the light map: its 16 colours take
# two lines (upper bits, lower bits), in which no pixel uses it. Lights 2p and 2p + 1 are mirror images and rest together, for four lines; light 1 is the middle.
LW,LH,EVENTS=1280,464,247; ORDER=[1]+[c for p in(3,6,1,4,7,2,5) for c in(2*p,2*p+1)]      # event e: lines 2e - 30 and 2e - 29 of the light map, light ORDER[e % 15]
def sched(l):                                                  # l: the light on every pixel -> light of each event, lights and which of them may be used on every line
    C=np.zeros((LH,16,3)); use=np.zeros((LH,16),bool); use[:,0]=True; L=np.zeros((EVENTS,3))
    def across(y):                                             # 15 lights, spread over what a line needs, closer together in the dark
        v=l[int(np.clip(y,0,LH-1))]; v=v[np.linalg.norm(v,axis=1)>0]
        if len(v)<2: return np.zeros((15,3))
        m=np.linalg.norm(v,axis=1); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0)*[1,1,1.5],axis=1)/((m[1:]+m[:-1])/2+.08)**.5)]; r=np.stack([np.interp((np.arange(15)+.5)/15*s[-1],s,v[:,q]) for q in range(3)],1); return (r+r[::-1]*[-1,1,1])/2
    for e in range(EVENTS):
        c=ORDER[e%15]; p=c>>1; n=4 if p else 2; s=(e-(c&1 if p else 0))*2-30; L[e]=across(s+15+n/2)[7+(p if c&1 else -p) if p else 7]; y=np.arange(LH)
        C[(y>=2*e-30)&(y<2*e),c]=L[e]; use[(y>=s+n)&(y<s+30),c]=True
    return L,C,use
# Error diffusion makes streaks where the lights change from line to line. So every pixel takes one of two entries, whose mixture comes nearest, by a blue noise pattern
def bluenoise(seed,w=128,h=64,sx=2.2,sy=1.1):                  # void and cluster; the pixels are twice as high as wide
    r=np.random.default_rng(seed); fx=np.minimum(np.arange(w),w-np.arange(w)); fy=np.minimum(np.arange(h),h-np.arange(h)); K=np.exp(-(fx[None]**2/(2*sx*sx)+fy[:,None]**2/(2*sy*sy)))
    add=lambda E,i,s:E+s*np.roll(K,(i//w,i%w),(0,1)); n=w*h; m=n//10; on=np.zeros(n,bool); on[r.choice(n,m,False)]=True; E=np.zeros((h,w)); rank=np.zeros(n)
    fullest=lambda E,o:np.where(o,E.ravel(),-1e9).argmax(); emptiest=lambda E,o:np.where(o,1e9,E.ravel()).argmin()
    for i in np.flatnonzero(on): E=add(E,i,1)
    for _ in range(4*m):
        a=fullest(E,on); on[a]=False; E=add(E,a,-1); b=emptiest(E,on); on[b]=True; E=add(E,b,1)
        if a==b: break
    o,e=on.copy(),E.copy()
    for k in range(m-1,-1,-1): a=fullest(e,o); o[a]=False; e=add(e,a,-1); rank[a]=k
    for k in range(m,n): b=emptiest(E,on); on[b]=True; E=add(E,b,1); rank[b]=k
    return ((rank+.5)/n).reshape(h,w)
@njit
def mix(F,C,use,key,rough,mask):                               # F (h,w,k): the goal; C (h,16,k): the entries on every line; key: which of the two gets the low half of the pattern; rough: what a coarse mixture costs
    h,wd,k=F.shape; o=np.zeros((h,wd),np.uint8); mh,mw=mask.shape
    for y in range(h):
        I=[(a,b) for a in range(16) for b in range(16) if use[y,a] and use[y,b] and (key[y,a]<key[y,b] or (key[y,a]==key[y,b] and a<b))]; D=np.zeros((len(I),k)); dd=np.zeros(len(I))
        for t in range(len(I)):
            for q in range(k): D[t,q]=C[y,I[t][1],q]-C[y,I[t][0],q]; dd[t]+=D[t,q]**2
        for x in range(wd):
            be=1e18; bt=0; bp=0.
            for t in range(len(I)):
                if dd[t]<1e-9: continue
                i=I[t][0]; dl=0.; e=0.
                for q in range(k): r=F[y,x,q]-C[y,i,q]; dl+=r*D[t,q]; e+=r*r
                p=min(max(dl/dd[t],0.),1.); e+=-2*p*dl+p*p*dd[t]+rough*p*(1-p)*dd[t]
                if e<be: be=e; bt=t; bp=p
            o[y,x]=I[bt][1] if bp>mask[y%mh,x%mw] else I[bt][0]
    return o
MIR=np.array([0,1]+[i^1 for i in range(2,16)]); whole=lambda b:np.hstack([b,MIR[b[:,::-1]]])
def span(e): return max(2*e-30,0),min(2*e,LH)
def on_lines(P,dark):                                          # colours of the events -> of the 16 lights on every line
    C=np.zeros((LH,16,16,3)); C[:,0]=dark
    for e in range(EVENTS): a,z=span(e); C[a:z,ORDER[e%15]]=P[e]
    return C
def fit_colours(b,T,P0,dark,sx=2.4,sy=1.2,mu=.03,keep=.02):    # the colours whose mixture, blurred, comes nearest to T (h,w,16,3): least squares, held a little at P0
    f=whole(b); g=lambda q:N.gaussian_filter(q,(sy,sx)); I=[]; R=T-g((f==0)*1.)[...,None,None]*dark; B=np.zeros((EVENTS,EVENTS)); V=np.zeros((EVENTS,48))
    for e in range(EVENTS):
        a,z=span(e); a2,z2=max(a-6,0),min(z+6,LH); q=np.zeros((z2-a2,LW))
        if z>a: q[a-a2:z-a2]=f[a:z]==ORDER[e%15]
        I.append((a2,z2,q,N.gaussian_filter(q,(sy,sx),mode='constant')))
    for e in range(EVENTS):
        a,z,q,s=I[e]; 
        if z<=a: continue
        V[e]=np.tensordot(s,R[a:z],((0,1),(0,1))).ravel()+mu*np.tensordot(q,T[a:z],((0,1),(0,1))).ravel()
        for j in range(e,min(e+23,EVENTS)):
            a1,z1,_,s1=I[j]; lo,hi=max(a,a1),min(z,z1)
            if hi>lo: B[e,j]=B[j,e]=(s[lo-a:hi-a]*s1[lo-a1:hi-a1]).sum()
        B[e,e]+=mu*q.sum()
    r=keep*np.maximum(np.diag(B),1)+1; return np.clip(np.linalg.solve(B+np.diag(r),V+r[:,None]*P0.reshape(EVENTS,-1)).reshape(EVENTS,16,3),0,255)
def carve(which=None):
    k=.10; V={}
    for n,h in heights().items():
        h=N.gaussian_filter(fit(h),(.7,1.2)); gy=N.sobel(h,0)/8*232/2.0; gx=N.sobel(h,1)/8*640/2.5; q=np.stack([-gx*k,-gy*k,np.ones_like(h)],2); q/=np.linalg.norm(q,axis=2,keepdims=True); V[n]=np.dstack([q,np.clip((h-.10)/.12,0,1)*.7])
    c=kmeans(np.concatenate([v.reshape(-1,4) for v in V.values()]),16,60); c[:,:3]/=np.linalg.norm(c[:,:3],axis=1,keepdims=True)
    X,Y=np.meshgrid((np.arange(LW)-LW/2+.5)/2,np.arange(LH)-LH/2+.5); z=44.; d=np.sqrt(X*X+Y*Y+z*z); at=np.clip(1.35/(1+(d/80)**2)-.12,0,1)*1.3
    l=np.stack([-X/d,-Y/d,z/d],2)*at[...,None];
    gold=np.array([255,186,92.]); base=np.array([64,92,112.])
    def f(a,L):
        m=np.linalg.norm(L,axis=1)+1e-6; nn=c[a,:3]; m4=np.clip(c[a,3]/.7,0,1)[:,None]; dif=np.clip((nn*L).sum(1),0,None)
        hv=L/m[:,None]+[0,0,1]; hv/=np.linalg.norm(hv,axis=1,keepdims=True); sp=np.clip((nn*hv).sum(1),0,1)**26*m
        col=base*(1-m4)+gold*m4; return col*(dif[:,None]*1.35+.015)*[1,.97,.92]+sp[:,None]*np.array([255,236,200])*(.25+.55*m4)+np.array([2,3,9])
    L,_,use=sched(l); M=bluenoise(1); M2=bluenoise(5); sixteen=np.arange(16); on=lambda v:np.clip(f(np.tile(sixteen,len(v)),np.repeat(v,16,0)),0,255).reshape(-1,16,3); full=np.ones((H,16),bool)
    surf={n:mix(v,np.repeat(c[None],H,0),full,np.tile(c[:,1]+.3*c[:,0],(H,1)),.2,M2) for n,v in V.items()}
    share=np.sqrt(np.mean([np.bincount(A.ravel(),minlength=16)/A.size for A in surf.values()],0)+.01); lum=np.array([.3,.55,.15]); see=lambda q:(q@lum)*share      # what counts: the brightness of every surface, by its share
    T=on(l.reshape(-1,3)).reshape(LH,LW,16,3); G=see(T); G=np.dstack([G[:,:W],G[:,W:][:,::-1]]); dark=on(np.zeros((1,3)))[0]; P=P0=on(L)      # left half, and the right one that mirrors it
    for i in range(3): Q=see(on_lines(P,dark)); Q=np.dstack([Q,Q[:,MIR]]); B=mix(G,Q,use,Q.sum(2),.05,M); P=fit_colours(B,T,P0,dark); print('light',i)
    P,dark=P.round(),dark.round(); np.pad(np.vstack([P,dark[None]]).reshape(-1,3).astype('u1'),((0,0),(1,0))).tofile(D+'data/tints.bin'); save('lampmap',B)      # the colours of the 16 surfaces for every event, and in the dark
    F=whole(B); K=on_lines(P,dark)
    for n,A in surf.items(): save(n,A); ox,oy=(640-320,232-100); q=K[oy:oy+H][np.arange(H)[:,None],F[oy:oy+H,ox:ox+W],A]; Image.fromarray(np.repeat(q.astype('u1'),2,0)).save(D+f'../check/pre_{n}.png')
def ramp(stops,t): s=np.array(stops,float); x=np.linspace(0,1,len(s)); return np.stack([np.interp(t,x,s[:,i]) for i in range(3)],-1)
def xray():
    o=load('beetle','L')/255; i=load('inside','L')/255; t=(np.arange(16)/15.)[:,None]
    A=diffuse((o**.8)[...,None],t,.0,rng.random((H,W))); ti=(np.arange(15)/14.)[:,None]; B=diffuse((np.clip(i*1.1,0,1)**.8)[...,None],ti,.0,rng.random((H,W)))+1
    shell=[[4,3,10],[36,16,62],[104,28,92],[206,72,70],[255,176,84],[255,248,220]]; ray=[[0,8,14],[0,46,58],[10,120,130],[110,220,210],[240,255,250]]
    def f(a,b): a1=a/15.; b1=np.clip((b-1)/14.,0,1); return np.where((b==0)[:,None],ramp(shell,a1),ramp(ray,b1)+ramp(shell,a1)*.16)
    p=pal(f); p[241]=[70,44,20]; p[242]=[190,130,60]; p[243]=[255,232,170]; pals['pal_xray']=p; save('shell',A); save('inside',B,True); X,Y=np.meshgrid(np.arange(W)/2,np.arange(H)); m=(X-150)**2+(Y-120)**2<64**2; show('xray',p,A,np.where(m,B,0))
def caustic(w,h,sx,sy,ph):                                     # a sum of folded waves; repeats at w x h
    u,v=np.meshgrid(np.arange(w)/w*2*np.pi*sx,np.arange(h)/h*2*np.pi*sy); i=u.copy(); j=v.copy(); c=np.ones_like(u); inten=.005
    for n in range(5):
        t=ph*(1-3.5/(n+1)); i2=u+np.cos(t-i)+np.sin(t+j); j2=v+np.sin(t-j)+np.cos(t+i); i,j=i2,j2; c+=1/np.sqrt((1/(np.sin(i+t)/inten+1e-9)*1)**2*0+(np.sin(i+t)/inten)**2+(np.cos(j+t)/inten)**2+1e-9)
    c/=5; c=1.17-c**1.4; return np.abs(c)**8
def water():
    im=load('pool',w=704); v=im/255; c=kmeans(v,16); A=diffuse(v,c,.01,rng.random((H,704)))
    out=[]
    for k,(sx,sy,ph) in enumerate(((3,2,23.),(2,3,41.))):
        q=caustic(768,256,sx,sy,ph); r=q.ravel().argsort().argsort().reshape(q.shape)/q.size; q=N.gaussian_filter(np.clip((r-.45)/.55,0,1)**2.2,(.6,1),mode='wrap'); q/=q.max(); out.append(q)
    lv=(np.arange(4)/3.)[:,None]; L=[diffuse(np.tile(q,(2,1))[...,None],lv,0.,np.zeros((512,768))) for q in out]; L=[np.vstack([l[128:384],l[128:384]]) for l in L]
    def f(a,b):
        x=(b&3)/3.; y=(b>>2)/3.; g=.42+.30*x+.30*y+1.0*x*y; col=c[a]*255; return col*g[:,None]*np.array([.62,.98,1.0])*1.02+(x*y)[:,None]*np.array([60,60,40])+(x+y)[:,None]*np.array([0,8,12])+[0,10,22]
    p=pal(f); pals['pal_water']=p; save('pool',A); save('waves',L[0],n=2); save('waves2',L[1],n=2); show('water',p,A[:,32:672],L[0][:H,:W]|L[1][60:60+H,40:40+W]<<2)
which=sys.argv[1:] or ['carve','xray','water']; os.makedirs(D+'data',exist_ok=True)
for w in which:
    globals()[w]()
    for n,p in pals.items(): open(D+f'src/{n}.h','w').write(f'// made by art.py\nstatic const u16 {n}[512] = {{'+','.join(map(str,words(p)))+'};\n')
