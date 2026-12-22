"""The choreography: the shadow's outline for every field, clipped to the screen, and the man's sprite frames."""
import sys; from pathlib import Path
import numpy as np, cv2
from puppet import figure,travel,STRIDE
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools')); from lzmain import encode as lz
H=Path(__file__).resolve().parent; END=1056; WALL,FOOT,MX,MAN=218,238,87,72          # rows of the wall's base and his feet; where he stops; his height
NOTICE,PEEL,GO,BOW,CLOAK,NIGHT=216,288,384,672,744,840; SS=4; OX=16; W_,H_=352,256
def ss(t,a,b): u=np.clip((t-a)/(b-a),0,1); return u*u*(3-2*u)
def mix(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
REST=(3,6)
def man(t):
    """his pose and place at field t"""
    ph=.5+min(t,120)/48; x=MX-(travel(3.)-travel(ph))*MAN/100; k=dict(ph=ph,walk=1-ss(t,112,136))
    if t>=136:
        look=8*ss(t,232,244)+8*ss(t,430,520)+12*ss(t,560,640); k.update(head=look,lean=5*ss(t,276,284)-3*ss(t,330,380),crouch=.25*ss(t,284,290)*(1-ss(t,300,330)))
        a=ss(t,340,364)*(1-ss(t,470,500)); b=ss(t,NIGHT+36,NIGHT+60)
        k['armf']=mix(mix(REST,(118,72-10*np.cos(t*.4)*(a>.99)),a),(112,18),b); k['armb']=REST; k['hat']=float(ss(t,NIGHT+40,NIGHT+60))
    return k,x
# ---- the way of the shadow: along the ground, up the right edge, along the top
R,XR,YT,X0,X1=38,317,3,150,166; LEN=[XR-R-X0,np.pi/2*R,WALL-YT-2*R,np.pi/2*R,XR-R-X1]; TOTAL=sum(LEN)
def path(d):
    for i,l in enumerate(LEN):
        if d<=l or i==4: break
        d-=l
    if i==0: return X0+d,WALL,0
    if i==1: a=d/R; return XR-R+R*np.sin(a),WALL-R+R*np.cos(a),a
    if i==2: return XR,WALL-R-d,np.pi/2
    if i==3: a=d/R; return XR-R+R*np.cos(a),YT+R-R*np.sin(a),np.pi/2+a
    return XR-R-d,YT,np.pi
S0,S1=84,120; ts=np.arange(GO,BOW+1); size=lambda t:S0+(S1-S0)*ss(t,GO,BOW)
inc=np.array([(travel((t+1-GO)/48)-travel((t-GO)/48))*size(t)/100 for t in ts[:-1]]); KS=TOTAL/inc.sum(); DIST=np.concatenate([[0],np.cumsum(inc)*KS]); S0*=KS; S1*=KS
def sub(p,n=3): q=np.roll(p,-1,0); return np.stack([p+(q-p)*i/n for i in range(n)],1).reshape(-1,2)
def cast(p,x):
    """the sun: a flat shadow over the pavement that folds up the wall"""
    s=MAN/100; h=np.maximum(p[:,1]*s,0); l=p[:,0]*s; h0=17.; g=np.minimum(h,h0)/h0; up=np.maximum(h-h0,0)
    return np.stack([x+l*(1+.25*g)+g*34+up*.22,FOOT-(FOOT-WALL)*g-up*1.42],1)
def place(p,x,y,a,s): s=s/100; X,Y=p[:,0]*s,p[:,1]*s; return np.stack([x+X*np.cos(a)-Y*np.sin(a),y-X*np.sin(a)-Y*np.cos(a)],1)
def shadow(t):
    """-> polygons on the screen"""
    k,x=man(t)
    if t<54: return [cast(sub(p),x) for _,p in figure(**k)[0]]+[np.array([[-40,-9]]+[[352*(1-ss(t,8,52))-16+7*np.sin(y*.06+t*.15),y] for y in range(-9,265,3)]+[[-40,264]])]
    if t<PEEL:
        if t>=150: k=dict(walk=0,armf=REST,armb=REST)
        a=ss(t,NOTICE,NOTICE+16)*(1-ss(t,256,276))
        if t>=150: k['armf']=mix(REST,(112,22),a); k['hat']=float(ss(t,NOTICE+12,NOTICE+24)*(1-ss(t,250,262))); k['lean']=9*k['hat']
        return [cast(sub(p),x) for _,p in figure(**k)[0]]
    if t<GO:
        u=ss(t,PEEL,PEEL+44); st=ss(t,340,352)*(1-ss(t,364,380)); go=ss(t,372,GO)
        c=ss(t,PEEL,PEEL+20)*(1-ss(t,PEEL+28,PEEL+48))
        k=dict(ph=0,walk=go,crouch=.9*c,lean=6*c,armf=mix(mix(REST,(150,18),st),(-23,14),go),armb=mix(mix(REST,(-150,-18),st),(28,34),go),head=14*st,spread=.25*st,lift=0)
        P=[sub(p) for _,p in figure(**k)[0]]; return [cast(p,MX)*(1-u)+place(p,X0,WALL,0,S0)*u for p in P]
    if t<BOW: x,y,a=path(DIST[t-GO]); return [place(p,x,y,a,size(t)) for _,p in figure(ph=(t-GO)/48,walk=1,tail=3*np.sin(t/48*4*np.pi)+2)[0]]
    st=ss(t,BOW,BOW+16); hi=ss(t,BOW+16,BOW+32)*(1-ss(t,BOW+52,BOW+66)); op=ss(t,CLOAK-8,CLOAK+14)
    k=dict(ph=0,walk=1-st,armf=mix(mix(mix((-23,14),REST,st),(112,22),hi),(118,-8),op),armb=mix(mix((28,34),REST,st),(-118,8),op),hat=float(ss(t,BOW+26,BOW+36)*(1-ss(t,BOW+50,BOW+58))),lean=9*hi,spread=1.2*op)
    P=[place(p,X1,YT,np.pi,S1) for _,p in figure(**k)[0]]
    if t>CLOAK:
        q=t-CLOAK; w=205*ss(q,-4,16); d=40+260*np.clip((q-14)/78,0,1)**2.1; X=np.linspace(-1,1,81); amp=min(d*.16,24)*(1-.0*q)
        hem=d*(1-.36*np.abs(X)**1.6*(1-ss(q,30,84)))-amp*np.abs(np.sin(X*np.pi*3+.0*q))**.7*1+5*np.sin(X*7+q*.17)
        P.append(np.concatenate([[[X1+w,-12],[X1-w,-12]],np.stack([X1+X*w,hem],1)]))
    return P
def trace(m,eps=.7):
    """a picture four times the size -> its corners on the screen, and how many rows from the top are full"""
    fr=(m>0).all(1); F=H_ if fr.all() else int(np.argmin(fr))//SS                                  # rows that are full from edge to edge
    if F==H_: return [],F
    m=m.copy(); m[:max(F-1,0)*SS]=0
    cs,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); out=[]
    for c in cs:
        if cv2.contourArea(c)<(26 if eps<.9 else 48)*SS*SS/4: continue
        q=cv2.approxPolyDP(c,eps*SS,True)[:,0]; q=np.stack([np.clip(np.round(q[:,0]/SS),0,W_-1),np.clip(np.round(q[:,1]/SS),0,H_-1)],1).astype(int)
        q=q[np.any(q!=np.roll(q,1,0),1)]
        if len(q)>2: out.append(q)
    return out,F
def record(f):
    """first and last row, first and last word, contours, full rows above; each contour: moves, x, y, then (dx, dy) in bytes; it ends where it began"""
    cs,F=f
    if not cs: return F.to_bytes(2,'big')+bytes(8),[],60
    lo=np.full(H_,99); hi=np.full(H_,-1)                      # the words each row needs, then the two boxes that cover them best
    for q in cs:
        for (xa,ya),(xb,yb) in zip(q,np.roll(q,-1,0)):
            n=max(abs(yb-ya),1); 
            for i in range(n+1): y=ya+(yb-ya)*i//n; x=xa+(xb-xa)*i/n; lo[y]=min(lo[y],int(x-1.5*abs(xb-xa)/n)//16 if n else 0,int(min(xa,xb) if n==1 else x)//16); hi[y]=max(hi[y],int(x+1.5*abs(xb-xa)/n)//16)
    lo=np.maximum(lo,0); hi=np.minimum(hi,21); r=np.where(hi>=0)[0]; y0,y1=max(r[0],min(F,r[-1])),r[-1]; box=lambda a,b:(a,b,int(lo[a:b+1].min()),int(hi[a:b+1].max())); ar=lambda k:(k[1]-k[0]+1)*(k[3]-k[2]+2)
    best=[box(y0,y1),(0,0,0,0)]; cost=ar(best[0])
    for s in range(y0+4,y1-4):
        k=[box(y0,s),box(s+1,y1)]; c=ar(k[0])+ar(k[1])+60
        if c<cost: best,cost=k,c
    b=bytearray(F.to_bytes(2,'big')); out=[]
    for k in best: b+=bytes([int(v) for v in k])
    for q in cs:
        q=np.concatenate([q,q[:1]]); x,y=(int(v) for v in q[0]); mv=[]
        for d in np.diff(q,axis=0):
            n=int(-(-max(abs(d))//127)) or 1; a=[np.round(d*i/n).astype(int) for i in range(n+1)]; mv+=[a[i+1]-a[i] for i in range(n)]
        # level moves cost nothing: join them to the next
        for i in range(0,len(mv),24):
            z=mv[i:i+24]; out.append((sum(1 for d in z if d[1]),len(z).to_bytes(2,'big')+x.to_bytes(2,'big')+y.to_bytes(2,'big')+b''.join(bytes([int(d[0])&255,int(d[1])&255]) for d in z))); x+=int(sum(d[0] for d in z)); y+=int(sum(d[1] for d in z))
    return bytes(b),out,int(cost)
# ---- the man: 48 x 84, three attached pairs, in the four night colours: 1 sky 2 far 8 near 10 light
SW,SHH=48,84; PART=dict(coat=8,back=8,leg=8,shoe=8,skin=10,arm=2,scarf=10,hat=8,band=10)
def sprite(k):
    Q=8; m=np.zeros((SHH*Q,SW*Q),np.uint8)
    for n,p in figure(**k)[0]: cv2.fillPoly(m,[np.round((p*[1,-1]*MAN/100+[SW/2-1,SHH-3])*Q*16).astype(np.int32)],PART[n],cv2.LINE_8,4)
    b=m.reshape(SHH,Q,SW,Q).transpose(0,2,1,3).reshape(SHH,SW,-1); cnt=np.stack([(b==v).sum(-1) for v in (0,8,2,10)],-1).astype(float); cnt[...,3]*=1.25; o=np.array([0,8,2,10])[cnt.argmax(-1)]
    lit=(o==8)&(np.roll(o,1,1)==0)&(np.arange(SW)>0); lit[:18]=0; o[lit]=2; return o
def sprbytes(o):
    b=bytearray()
    for p in range(3):
        for a in (0,2):
            q=o[:,p*16:p*16+16]; w=1<<np.arange(15,-1,-1)
            for y in range(SHH):
                for z in (0,1): b+=int((((q[y]>>(a+z))&1)*w).sum()).to_bytes(2,'big')
    return bytes(b)
def men(tl):
    """tl: (pose, place) for every field of all scenes he is in -> frames, sequence, places"""
    seq=[];xs=[];F={}
    q=lambda v,s:tuple(np.round(np.asarray(v,float)/s)*s) if np.ndim(v) else float(np.round(v/s)*s)
    st=dict(head=6,lean=3,armf=13,armb=13,hat=1,crouch=.12,walk=.34)
    for k,x in tl:
        k={a:q(b,st[a]) if a in st else b for a,b in k.items()}
        if k.get('walk',1)==0: k['ph']=0
        b=sprbytes(sprite(k)); seq.append(F.setdefault(b,len(F))); xs.append(round(x)-SW//2+1)
    (H/'data/man.bin').write_bytes(lz(b''.join(F))); print('man frames',len(F)); return seq,xs,len(F)
