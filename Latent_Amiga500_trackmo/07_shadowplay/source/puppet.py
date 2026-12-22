"""The little man, side view, walking to the right: polygons in units of his height (100), feet at y=0, y up."""
import numpy as np
T=2*np.pi
def bump(p,c,w): d=(p-c+.5)%1-.5; return np.exp(-(d/w)**2)
def circle(c,r,n=20,sx=1,sy=1): a=np.arange(n)*T/n; return np.stack([c[0]+r*sx*np.cos(a),c[1]+r*sy*np.sin(a)],1)
def capsule(a,b,ra,rb,n=9):
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; an=np.arctan2(d[1],d[0]); u=np.linspace(np.pi/2,3*np.pi/2,n)+an; v=np.linspace(-np.pi/2,np.pi/2,n)+an
    return np.concatenate([a+ra*np.stack([np.cos(u),np.sin(u)],1),b+rb*np.stack([np.cos(v),np.sin(v)],1)])
def rot(p,c,a): p=np.asarray(p,float)-c; s,k=np.sin(a),np.cos(a); return np.stack([p[...,0]*k-p[...,1]*s,p[...,0]*s+p[...,1]*k],-1)+c
def smooth(p,k=2):
    """Chaikin: rounder corners"""
    for _ in range(k): q=np.roll(p,-1,0); p=np.stack([.75*p+.25*q,.25*p+.75*q],1).reshape(-1,2)
    return p
TH,SH=23.,23.                                              # thigh, shin
def leg(ph,amp=1.):
    """angles from gait measurements, roughly: hip and knee over one cycle, heel strike at 0"""
    hip=np.radians(4+23*np.cos(T*ph)-3*np.cos(2*T*ph))*amp; knee=np.radians(5+13*bump(ph,.14,.09)+56*bump(ph,.72,.13))*amp
    foot=np.radians(16*bump(ph,.0,.07)-34*bump(ph,.62,.09)+6*bump(ph,.85,.1))*amp
    return hip,knee,foot
def limb(h,a):
    hip,knee,foot=a; k=h+TH*np.array([np.sin(hip),-np.cos(hip)]); s=hip-knee; an=k+SH*np.array([np.sin(s),-np.cos(s)]); f=s*.55+foot
    heel=rot([an+[-2.6,-3.6]],an,f)[0]; toe=rot([an+[8.2,-4.0]],an,f)[0]; return k,an,heel,toe
def figure(ph=0,walk=1.,lean=0.,head=0.,armf=None,armb=None,hat=0.,tail=0.,crouch=0.,spread=0.,lift=0.,woman=0,swing=0.):
    """walk 0..1 blends from standing; armf/armb: (shoulder, elbow) degrees, 0 hangs down, 90 is forward;
    hat: 0 on the head, 1 raised in the front hand. -> list of (part, polygon), the hip's height"""
    H=np.zeros(2); L=[]
    for p in (ph%1,(ph+.5)%1):
        a=np.array(leg(p))*walk
        if walk<1: a+=(1-walk)*np.radians([3 if p==ph%1 else -4,2,2])
        a+=np.radians([crouch*38,crouch*76,crouch*30]); L.append(limb(H,a))
    low=min(min(l[2][1],l[3][1]) for l in L)-1.5; H=np.array([0,-low+lift]); L=[tuple(q+H for q in l) for l in L]
    la=np.radians(-3-2.5*walk-lean); up=np.array([-np.sin(la),np.cos(la)]); fw=np.array([np.cos(la),np.sin(la)]); 
    S=H+up*30; N=H+up*36; C=N+up*8.5+fw*1.2; ha=la+np.radians(head); P=[]
    sw=np.sin(T*(ph-.0)+np.pi/2)*walk
    af=armf if armf is not None else (-26*sw+3,14+10*(1-sw)*walk); ab=armb if armb is not None else (26*sw+2,14+10*(1+sw)*walk)
    def arm(a,part):
        s=np.radians(a[0])+la; e=s+np.radians(a[1]); q=S-up*2.5; el=q+15*np.array([np.sin(s),-np.cos(s)]); h=el+13*np.array([np.sin(e),-np.cos(e)])
        P.append((part,capsule(q,el,3.6,2.9))); P.append((part,capsule(el,h,3.0,2.3))); P.append(('skin',circle(h+(h-el)/13*2.4,2.5,12))); return h
    arm(ab,'back')
    for i,l in ((1,L[1]),(0,L[0])):
        k,an,heel,toe=l; n='leg' if i==0 else 'back'; P+= [(n,capsule(H,k,4.6,3.6)),(n,capsule(k,an,3.5,2.5)),('shoe',np.concatenate([capsule(heel+[0,1.3],toe+[0,.9],2.2,1.6)])),('shoe',capsule(an,heel+[1.5,1.5],2.3,2.3))]
    # the coat: down to the knees, its hem pushed by the legs, a tail that lags
    kx=[l[0][0] for l in L]; hy=H[1]-20; f=max(max(kx)+5.5,7.5); b=min(min(kx)-6.5,-8)-tail; sway=2.5*np.sin(T*(2*ph)-1)*walk
    if spread>0: f+=spread*30; b-=spread*30
    coat=np.array([N+fw*-3.2,S+fw*-6.8,S+up*-10+fw*-6.6,H+up*8+fw*-5.6,H+fw*-7.2,[b*.8,H[1]-10],[b-1.5,hy-2+sway+spread*6],[b*.45,hy-1.2],[(f+b)/2,hy-.6-sway*.3],[f*.6,hy-1],[f+.8,hy-.6-sway*.5+spread*6],[f*.86,H[1]-9],H+fw*6.4,H+up*8+fw*5.6,S+up*-9+fw*7.4,S+fw*5.4,N+fw*3.4])
    if woman:                                               # a wide dress to the ankles instead of the coat
        w=15+spread*13; z=12+3*spread; coat=np.array([N+fw*-2.6,S+fw*-5.8,S+up*-10+fw*-4.4,H+up*9+fw*-3.6,H+fw*-6,[-w*.7+swing*4,H[1]-14],[-w-2+swing*9,z+3+3*np.sin(swing*3)],[-w*.45+swing*8,z-2],[swing*7,z-.5],[w*.5+swing*8,z-2],[w+2+swing*9,z+3-3*np.sin(swing*3)],[w*.7+swing*4,H[1]-14],H+fw*5.4,H+up*9+fw*4,S+up*-7+fw*7.2,S+fw*4.8,N+fw*2.8])
    P.append(('coat',smooth(coat)))
    if not woman: P.append(('scarf',capsule(N+fw*-2.8+up*.6,N+fw*3.4+up*.2,2.5,2.4))); sc=N-fw*3; woman or P.append(('scarf',smooth(np.array([sc,sc+[-6-3*walk,-1.5+sway*.6],sc+[-12-5*walk-tail*.6,-3+sway*1.6],sc+[-11-5*walk-tail*.6,-7+sway*1.4],sc+[-5-2*walk,-5+sway*.4],sc+[0,-3.4]]),1)))
    c=lambda q:rot(np.array(q,float)+C,C,ha)
    P.append(('skin',c(circle((0,0),6.4,20,.95,1.05)))); P.append(('skin',c([(4.6,2.4),(9.6,-1.0),(8.8,-2.2),(5.2,-2.4)]))); P.append(('skin',c(smooth(np.array([(1,-3),(6.2,-3.6),(6.4,-6.4),(3,-7.4),(-2,-5)]),1))))
    hc=C.copy(); 
    front=arm(af,'arm')
    hatp=np.array([(-6.0,3.2),(-6.2,7.5),(-5.2,12.2),(-1.2,13.2),(.6,11.8),(2.6,13.0),(5.6,11.4),(6.4,3.2)]); brim=np.array([(-12.5,3.0),(-7,4.6),(6.5,4.4),(13.2,2.2),(12.2,1.0),(5.5,1.6),(-6,1.8),(-12.3,1.2)]); band=np.array([(-6.1,4.2),(-6.2,6.4),(6.2,6.2),(6.4,4.0)])
    if woman:
        P+=[('hat',c(circle((-1.6,2.2),7.2,20,1.05,1.0))),('hat',c(circle((-8.6,5.6),4.4,16))),('hat',c(smooth(np.array([(-6,0),(-10,-3-swing*2),(-15-swing*5,-9),(-10-swing*3,-8),(-5,-5)]),1)))]; return P,H
    if hat>0: d=(front-C+np.array([2,2]))*hat; at=ha+np.radians(-14*hat)
    else: d=np.zeros(2); at=ha
    h=lambda q:rot(np.array(q,float)+C,C,at)+d
    P+=[('hat',h(smooth(brim,1))),('hat',h(smooth(hatp,1))),('band',h(band))]
    return P,H
def stance_speed(n=96):
    """how far the body moves in each n-th of a cycle so that the foot on the ground stays put (height 100)"""
    x=[]
    for i in range(n+1):
        P=[]
        for j,p in enumerate(((i/n)%1,(i/n+.5)%1)): P.append(limb(np.zeros(2),leg(p)))
        q=[(min(l[2][1],l[3][1]),(l[2][0] if l[2][1]<l[3][1] else l[3][0])) for l in P]; x.append([a for l in P for a in (l[2],l[3])])
    x=np.array(x); d=np.zeros(n)
    for i in range(n): k=int(np.argmin(x[i,:,1]+x[i+1,:,1])); d[i]=x[i,k,0]-x[i+1,k,0]
    d=np.clip(d,.05,None); k=np.array([1,2,3,2,1.]); return np.convolve(np.concatenate([d[-2:],d,d[:2]]),k/k.sum(),'valid')
STEP=stance_speed(); CUM=np.concatenate([[0],np.cumsum(STEP)]); STRIDE=CUM[-1]   # one full cycle, two steps
def travel(ph): c=np.floor(ph); return c*STRIDE+np.interp((ph-c)*96,np.arange(97),CUM)
if __name__=='__main__':
    import cv2; print('stride',STRIDE); W=np.full((330,1700,3),240,np.uint8)
    col=dict(coat=(60,30,30),back=(40,20,20),leg=(50,25,25),shoe=(20,10,10),skin=(150,190,240),arm=(80,50,50),scarf=(60,60,200),hat=(40,20,20),band=(60,60,200))
    pose=[dict(ph=i/12) for i in range(12)]+[dict(walk=0),dict(walk=0,armf=(120,60),hat=.0),dict(walk=0,armf=(110,20),hat=1),dict(walk=0,head=25),dict(walk=0,crouch=1),dict(walk=0,spread=1,armf=(100,10),armb=(-100,-10))]
    for i,k in enumerate(pose):
        for n,p in figure(**k)[0]: cv2.fillPoly(W,[np.round((p*[1,-1]*1.45+[60+(i%14)*118,150+160*(i//14)])*16).astype(np.int32)],col[n],cv2.LINE_AA,4)
    cv2.imwrite(str(Path(__file__).resolve().parents[1]/'check/pup.png'),W)
