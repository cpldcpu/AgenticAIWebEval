"""Outlines of every other scene: each function returns the shadow as a yes/no picture, four times the screen's size."""
import sys; from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageFont, ImageDraw
from puppet import figure,travel,STRIDE
import show; from show import ss,mix,sub,place,cast,man,WALL,FOOT,MX,MAN,SS,OX,W_,H_
ART=Path(__file__).resolve().parent/'art/codex'; BAR=96; GW,GH=W_*SS,H_*SS
YY,XX=np.mgrid[:GH,:GW].astype(np.float32); XX=XX/SS-OX; YY=YY/SS
def blank(): return np.zeros((GH,GW),np.uint8)
def poly(ps,m=None):
    m=blank() if m is None else m
    for p in ps: cv2.fillPoly(m,[np.round((np.asarray(p,float)+[OX,0])*SS*16).astype(np.int64).clip(-400000,400000).astype(np.int32)],255,cv2.LINE_8,4)
    return m
def disk(x,y,r): return (XX-x)**2+(YY-y)**2<r*r if r>0 else np.zeros((GH,GW),bool)
def wave(t,k=.05,a=6): return a*np.sin(XX*k+t*.13)+a*.5*np.sin(XX*k*2.3-t*.17)
_c={}
def once(f):
    def g(*a):
        k=(f.__name__,a)
        if k not in _c: _c[k]=f(*a)
        return _c[k]
    return g
# ---- 0: LATENT, and the sun that walks around the letters
LX,LY,LW=8,66,232
@once
def letters():
    a=np.asarray(Image.open(ART/'logo.png').convert('RGB')).astype(int); k=~((a[...,0]>200)&(a[...,2]>200)&(a[...,1]<90)); ys,xs=np.where(k); k=k[ys.min():ys.max()+1,xs.min():xs.max()+1]
    h=round(LW*k.shape[0]/k.shape[1]); s=cv2.resize((k*255).astype(np.uint8),(LW*SS,h*SS),interpolation=cv2.INTER_AREA)>127; m=np.zeros((GH,GW),bool); m[LY*SS:(LY+h)*SS,(LX+OX)*SS:(LX+OX+LW)*SS]=s
    return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))>0
def throw(m,dx,dy):
    """everything between the letters and their shadow's end, but not the letters"""
    o=m.copy(); n=1; dx,dy=dx*SS,dy*SS; N=int(np.ceil(np.log2(max(abs(dx),abs(dy),1)/6+1)))+1; f=o.astype(np.uint8)
    L=2**N
    for i in range(N): M=np.float32([[1,0,dx*2**i/L],[0,1,dy*2**i/L]]); f=np.maximum(f,cv2.warpAffine(f,M,(GW,GH),flags=cv2.INTER_NEAREST))
    return (f>0)&~cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
def logo(t):
    if t<2*BAR: return np.ones((GH,GW),bool)
    a=ss(t,2.3*BAR,7.3*BAR); dx=62-124*a; dy=16+26*np.sin(np.pi*a)
    m=throw(letters(),dx,dy); r=470*ss(t,2*BAR,3.2*BAR); 
    if t<3.4*BAR: m|=~disk(-20,-10,r)
    if t>7*BAR: m|=~disk(330,280,500*(1-ss(t,7*BAR,8*BAR-22)))
    return m
# ---- 1: the title, written by nobody
@once
def words():
    im=Image.new('L',(GW,GH)); d=ImageDraw.Draw(im); 
    for s,y,size in (('SHADOW',26,84),('PLAY',104,122)):
        f=ImageFont.truetype('C:/Windows/Fonts/BAUHS93.TTF',size*SS); b=d.textbbox((0,0),s,font=f); w=(b[2]-b[0]); sc=min(1,252*SS/w); f=ImageFont.truetype('C:/Windows/Fonts/BAUHS93.TTF',int(size*SS*sc)); b=d.textbbox((0,0),s,font=f); d.text(((142+OX)*SS-(b[0]+b[2])/2,y*SS-b[1]),s,255,font=f)
    return np.asarray(im)
def title(t):
    m=words(); s=.10*np.sin(t*2*np.pi/192)+.55*(1-ss(t,20,90))-.9*ss(t,5.1*BAR,5.7*BAR); k=1+.6*(1-ss(t,20,90))**2
    M=np.float32([[1,-s,s*206*SS],[0,k,(1-k)*206*SS]]); f=cv2.warpAffine(m,M,(GW,GH))>127
    lv=310*ss(t,8,72)-24
    if t<72: f|=YY-wave(t)<256-lv
    if t>5.2*BAR: f|=YY+wave(t)>262-300*ss(t,5.2*BAR,6*BAR-22)
    return f
# ---- 2: the square lives in show.py. 3: the theatre of animals
@once
def beast(n):
    a=np.asarray(Image.open(ART/f'a_{n}.png').convert('L'))<128; c,_=cv2.findContours(a.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(c,key=cv2.contourArea)[:,0].astype(float)
    c-=[(c[:,0].min()+c[:,0].max())/2,c[:,1].max()]; w,h=np.ptp(c[:,0]),np.ptp(c[:,1]); s=min(196/w,158/h); return (c*s)[::2]
CXT,CYT=160,208
def animal(n,t):
    p=beast(n).copy(); x,y=p[:,0],p[:,1]; h=-y/158; w=t*2*np.pi/48
    if n=='rabbit': x=x+np.maximum(h-.55,0)**1.5*46*np.sin(w); y=y*(1+.03*np.sin(w*2))
    if n=='bird': 
        f=.62+.42*np.cos(w*1); mid=-54; y=np.where(y<mid,mid+(y-mid)*f,y)-26-12*np.cos(w-1.2); x=x+10*np.sin(w/4)
    if n=='horse': a=.10*np.sin(w); x,y=x*np.cos(a)-(y+70)*np.sin(a),x*np.sin(a)+(y+70)*np.cos(a)-70; y=y-10-10*np.cos(w)
    if n=='elephant': x=x*(1+.02*np.sin(w))+h*6*np.sin(w/2); y=y*(1+.035*np.cos(w))
    if n=='dragon': x=x+h*h*20*np.sin(w/2); y=y*(1+.03*np.sin(w))
    return np.stack([x+CXT,y+CYT],1)
ACTS=[('rabbit',0),('bird',2.5),('horse',4.75),('elephant',7),('dragon',9.25),(None,12)]
def sdf(m): return cv2.distanceTransform(m,cv2.DIST_L2,3)-cv2.distanceTransform(255-m,cv2.DIST_L2,3)
def grown(p,z,c): return (p-c)*z+c
def theatre(t):
    b=t/BAR; i=max(k for k in range(5) if b>=ACTS[k][1]); n,b0=ACTS[i]; p=animal(n,t); c=np.array([CXT,CYT-62.])
    if t<56: p=grown(p,1+22*(1-ss(t,-6,56))**3,c)
    if i==4 and b>11.3: p=grown(p,1+26*ss(b,11.3,12.0)**2.2,c+[0,-8])
    m=poly([p]); m=m|(disk(CXT,130,250*ss(b,11.4,11.78))*255).astype(np.uint8) if b>11.35 else m; u=(b-ACTS[i+1][1]+.42)/.42
    if i<4 and u>0:
        u=float(ss(u,0,1)); d=sdf(m)*(1-u)+sdf(poly([animal(ACTS[i+1][0],t)]))*u; return cv2.GaussianBlur(d,(0,0),3)>0
    return m>0
# ---- 4: a carousel, turning in perspective; two bars a loop
@once
def pony():
    global CXT
    a=np.asarray(Image.open(ART/'a_carousel.png').convert('L'))<128; c,_=cv2.findContours(a.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(c,key=cv2.contourArea)[:,0].astype(float); c-=[(c[:,0].min()+c[:,0].max())/2,(c[:,1].min()+c[:,1].max())/2]; return (c/np.ptp(c[:,0]))[::4]
def carousel(t):
    cx,rot=163,(t/192)*2*np.pi/6; R=96; P=[]; el=lambda y,r,k:np.stack([cx+r*np.cos(np.arange(48)*np.pi/24),y+r*k*np.sin(np.arange(48)*np.pi/24)],1)
    P.append(el(206,110,.075)); P.append([(cx-110,206),(cx+110,206),(cx+104,214),(cx-104,214)]); P.append([(cx-7,60),(cx+7,60),(cx+9,206),(cx-9,206)])
    for k in range(6):
        a=rot+k*np.pi/3; z=np.sin(a); s=1/(1-.24*z); x=cx+R*np.cos(a)*s*.86; yb=203+7*z; bob=9*np.sin(t*2*np.pi/96+k*np.pi*2/3)
        w=-np.sin(a)*52*s; w=np.sign(w)*max(abs(w),7) if w else 7; h=52*s; yc=yb-44*s+bob; P.append(pony()*[w,h]+[x,yc]); q=1.3*s; P.append([(x-q,52),(x+q,52),(x+q,yb),(x-q,yb)])
    n=18; an=(np.arange(n*6+1)/(n*6)-.0)*np.pi; rim=[(cx-118*np.cos(v),60+9*np.sin(v)+5*abs(np.sin((v*n/np.pi+t/192*n/6*2)*np.pi))) for v in an]; P.append(rim+[(cx+118,48),(cx+60,30),(cx+22,16),(cx,8),(cx-22,16),(cx-60,30),(cx-118,48)])
    f=t*2*np.pi/48; P.append([(cx-1.2,-4),(cx+1.2,-4),(cx+1.2,12),(cx-1.2,12)]); return poly(P)>0
def fair(t):
    m=carousel(t%192); 
    if t<72: m|=~disk(163,120,300*ss(t,14,70))
    if t>8*BAR-52: m|=~disk(163,120,300*(1-ss(t,8*BAR-52,8*BAR-14)))
    return m
def fair_end(t): return fair(t+6*BAR)
# ---- 5: two shadows without people, daylight inside them
SW_=212
def pair(t):
    b=t/BAR; P=[]; sz=156; tw=2*np.pi*t/96
    if b<3.0:                                              # he waits, she comes; a bow
        w=ss(t,120,150)*(1-ss(t,232,250)); xw=302-(travel(4)-travel(4-min(max(t-110,0),130)/48))*0; ph=max(t-110,0)/48; xw=342-min(travel(ph)*sz*.93/100,342-206); go=1-ss(t,214,240)
        hi=ss(t,238,252)*(1-ss(t,268,282)); g=ss(t,262,286)
        k=dict(walk=0,armf=mix(mix((3,6),(112,22),hi),(82,12),g),armb=(3,6),hat=float(ss(t,244,252)*(1-ss(t,266,274))),lean=10*hi); P+=[place(sub(p),98,SW_,0,sz) for _,p in figure(**k)[0]]
        cu=ss(t,246,258)*(1-ss(t,262,276)); k=dict(ph=ph,walk=go,woman=1,crouch=.6*cu,spread=.5*cu,armf=mix((8,10),(80,14),g),armb=(-10-30*cu,8),swing=.6*np.sin(t*.12)*go)
        xw=xw-(206-166)*ss(t,250,288); P+=[place(sub(p)*[-1,1],xw,SW_,0,sz*.93) for _,p in figure(**k)[0]]; 
        dx=(140-112)*0; return P
    # the dance: they turn around each other, the pair turns flat to the light and back
    q=t-3*BAR; e=ss(q,0,40); cx=132+e*(58*np.sin(2*np.pi*q/(4*BAR))*(1-ss(q,6.6*BAR,7.6*BAR))+26*ss(q,6.6*BAR,7.6*BAR)); v=max(q,0)/BAR; an=np.pi*(np.floor(v)+ss(v%1,.52,1.0)); rise=5*abs(np.sin(2*np.pi*q/48))*e
    dip=ss(q,7*BAR,7.4*BAR); 
    for wm,off in ((0,0),(1,np.pi)):
        a=an+off; x=cx-34*np.cos(a); f=np.cos(a); f=np.sign(f if f else 1)*max(abs(f),.5); z=1+.05*np.sin(a)
        k=dict(ph=q/48+(.5 if wm else 0),walk=.55*e*(1-dip),armf=(88-20*np.sin(tw)*e*0,6) if not wm else (92,4),armb=(62,40) if not wm else (-46-30*e*abs(np.sin(tw/2)),10),woman=wm,swing=(1.2*np.sin(tw+.6)*e if wm else 0),spread=(.25+.75*e) if wm else .12*e,lean=(-2-14*dip) if wm else 2-8*dip)
        P+=[place(sub(p)*[f,1],x,SW_-rise*(1 if wm else .6),0,sz*z*(.93 if wm else 1)) for _,p in figure(**k)[0]]
    return P
def street(t):
    m=poly(pair(t))>0
    if t<64: m|=~disk(60,120,330*ss(t,0,64)); 
    if t>11*BAR: m|=disk(150,150,300*ss(t,11*BAR,12*BAR-8))
    return m
# ---- 6: the giant comes home. The man of show.py, his time stretched
FIN=10*BAR
def man2(t):
    """at the front of the night, hat in the air; then as before; then he leaves"""
    hold=1-ss(t,150,176); sal=ss(t,4.6*BAR,4.6*BAR+18)*(1-ss(t,6*BAR,6*BAR+18)); up=max(hold,sal); x=MX
    k=dict(ph=0,walk=0,armf=mix((3,6),(112,18),up),armb=(3,6),hat=float(up>.75) if up<1 else 1.,head=18*hold+7*ss(t,60,90)*(1-ss(t,180,220)),lean=8*sal)
    g=t-7*BAR
    if g>=0: ph=g/48; k=dict(ph=ph,walk=ss(g,0,20)); x=MX+travel(ph)*MAN/100
    return k,x
def finale(t):
    if t<.7*BAR: return np.ones((GH,GW),bool)
    k,x=man2(t); g=t-7*BAR
    if t<4*BAR:                                            # the night draws together: it was a man all the time
        s=170+3300*(1-ss(t,-.4*BAR,2.6*BAR))**2.4; u=ss(t,2.4*BAR,3.6*BAR); k=dict(walk=0,armf=(3,6),armb=(3,6),spread=.0); yb=WALL+(s-170)*.42; xx=170+(s-170)*.02
        P=[sub(p) for _,p in figure(**k)[0]]; return poly([cast(p,MX)*u+place(p,xx,yb,0,s)*(1-u) for p in P])>0
    if g<0: return poly([cast(sub(p),x) for _,p in figure(**k)[0]])>0
    # he goes; his shadow stays for a moment, looks after him, and runs
    st=1.35*BAR; r=max(g-st,0); ph=r/48*1.0; sx=MX+travel(r/30)*MAN/100 if r else MX; h=ss(g,40,60)*(1-ss(g,96,112))
    k=dict(ph=r/30,walk=ss(r,0,12),armf=mix((3,6),(118,60+8*np.sin(g*.5)),h) if not r else None,armb=(3,6) if not r else None,lean=6*ss(r,0,20),tail=6*ss(r,0,20))
    return poly([cast(sub(p),sx) for _,p in figure(**k)[0]])>0
LIST=dict(logo=(logo,8*BAR),title=(title,6*BAR),theatre=(theatre,12*BAR),fair=(fair,8*BAR),street=(street,12*BAR),finale=(finale,FIN))
LIST['square']=(None,show.END); LIST['fair0']=(fair,192); LIST['fair1']=(carousel,192); LIST['fair2']=(fair_end,192); del LIST['fair']
def shape(a):
    """one field -> contours, full rows at the top"""
    n,t=a
    if n=='square': m=poly(show.shadow(t)) if t<show.NIGHT else blank()+255
    else: m=LIST[n][0](min(t,LIST[n][1]-1)).astype(np.uint8)*255
    return show.trace(m,dict(fair0=1.0,fair1=1.0,fair2=1.0,theatre=.85,title=.8,logo=.8).get(n,.7))
def pack(cs,lim0,early=0):
    """records: fields to draw it in (0: nothing new) in the top four bits, pieces of outline in the first; full rows; two boxes;
    the pieces of every further field; the pieces. early: fields at the start that also clear what the last scene left"""
    b=bytearray(); t=0; L=len(cs); st={}; same=lambda p,q:p[1]==q[1] and len(p[0])==len(q[0]) and all(len(x)==len(y) and (x==y).all() for x,y in zip(p[0],q[0])); last=None
    def plan(c):
        head,pieces,area=show.record(c); g=[[]]; limit=lim0-(1500 if t<early else 0); room=limit-.9*area
        for n,p in pieces:
            if n*48>room and room<limit: g.append([]); room=limit
            g[-1].append(p); room-=n*48
        if 1.1*area>room: g.append([])
        return head,g
    while t<L:
        c=cs[t]
        if last is not None and same(c,last): b+=bytes(2); t+=1; st[0]=st.get(0,0)+1; continue
        head,g=plan(c); K=len(g)
        for _ in range(3):
            c=cs[min(t+K-1,L-1)]; head,g=plan(c)
            if len(g)==K: break
            K=len(g)
        if t+K>L: b+=bytes(2)*(L-t); print('  dropped at the end',K); break
        assert K<16; b+=(K<<12|len(g[0])).to_bytes(2,'big')+head
        for x in g[1:]: b+=len(x).to_bytes(2,'big')
        for x in g: b+=b''.join(x)
        st[K]=st.get(K,0)+1; last=c; t+=K
    return bytes(b),st
def build(names=None,only=False):
    """the long scenes are cut in two files, at a bar where the outline is whole"""
    from multiprocessing import Pool; import pickle
    c=show.H/'data/shapes.pkl'; C=pickle.loads(c.read_bytes()) if c.exists() else {}; lim=dict(theatre=3000,fair0=3900,fair1=3900,fair2=3900,square=4200,finale=4000,street=4300)
    if not only:
        names=names or list(LIST); jobs=[(n,t) for n in names for t in range(LIST[n][1])]
        with Pool(8) as P: out=P.map(shape,jobs,24)
        for n in names: C[n]=[o for (m,_),o in zip(jobs,out) if m==n]
        c.write_bytes(pickle.dumps(C))
    size={}
    for n in LIST:
        cs=C[n]; parts=[(n+'0',cs[:6*BAR]),(n+'1',cs[6*BAR:])] if n in ('theatre','street') else [(n,cs)]
        for m,x in parts: raw,st=pack(x,lim.get(n,4900),dict(square=62,theatre0=40).get(m,0)); z=show.lz(raw); (show.H/f'data/sh_{m}.bin').write_bytes(z); size[m]=len(raw); print(m,'raw',len(raw),'packed',len(z),'fields a picture',st)
    return size
if __name__=='__main__':
    from multiprocessing import Pool
    S=str(show.H/'../check')+'/'
    for n in sys.argv[1:] or [k for k in LIST if k!='square']:
        f,L=LIST[n]; T=np.linspace(0,L-1,32).astype(int); W=np.zeros((4*134,8*182),np.uint8)
        with Pool(8) as P: ms=P.map(f,T)
        for i,(t,m) in enumerate(zip(T,ms)): v=np.where(cv2.resize(m.astype(np.uint8)*255,(176,128),interpolation=cv2.INTER_AREA)>127,60,220).astype(np.uint8); cv2.putText(v,f'{t/BAR:.1f}',(4,12),0,.35,0); W[i//8*134:i//8*134+128,i%8*182:i%8*182+176]=v
        cv2.imwrite(S+f'sc_{n}.png',W)
