"""Flat-coloured vector movies with exact hidden surfaces. A frame is a stack of polygons; what stays visible is cut into a
map, and for each of three bitplanes only the edges are kept where the plane's bit changes. The Amiga draws those edges
and lets the blitter fill between them. Needs shapely."""
import os, sys, math; from pathlib import Path
for p in os.environ.get('PYLIB','').split(os.pathsep): p and sys.path.insert(0,p)
import numpy as np, shapely; from shapely.geometry import Polygon, LineString, Point, box; from shapely.ops import unary_union, polygonize; from shapely.prepared import prep
from shapely import affinity as AF
W,VH=320,208; SCR=box(0,0,319,207)
def edges(stack,tol=1.15):
    """Everything is rounded to whole pixels first; the faces of that net are polygons, so every plane's edges close"""
    P=[(q,c) for q,c in ((p.buffer(0).intersection(SCR),c) for p,c in stack) if q.area>.6]
    if not P: return [[],[],[]]
    def segs(g):
        out=set()
        for l in getattr(g,'geoms',[g]):
            c=[(int(round(x)),int(round(y))) for x,y in l.coords]
            for a,b in zip(c[:-1],c[1:]):
                if a!=b: out.add((min(a,b),max(a,b)))
        return out
    vis=[]; above=None
    for p,c in P[::-1]:
        v=p if above is None else p.difference(above); above=p if above is None else above.union(p)
        if v.area>.3: vis.append(v)
    S=segs(unary_union([LineString(r.coords) for v in vis for g in getattr(v,'geoms',[v]) if g.geom_type=='Polygon' for r in (g.exterior,*g.interiors)])); net=unary_union([LineString(x) for x in S]); mask={}
    pre=[(prep(p),c) for p,c in P[::-1]]
    for f in polygonize(net):
        q=f.representative_point(); c=next((c for p,c in pre if p.contains(q)),0)
        for r in (f.exterior,*f.interiors):
            for a,b in zip(r.coords[:-1],r.coords[1:]):
                a=(int(round(a[0])),int(round(a[1]))); b=(int(round(b[0])),int(round(b[1])))
                if a!=b: k=(min(a,b),max(a,b)); mask[k]=mask.get(k,0)^c
    mask={k:m for k,m in mask.items() if m}; at={}
    for k in mask:
        for v in k: at.setdefault(v,set()).add(k)
    for v in list(at):                          # a corner nobody would miss
        if len(at[v])!=2: continue
        k,l=at[v]
        if mask[k]!=mask[l]: continue
        a=k[0] if k[1]==v else k[1]; b=l[0] if l[1]==v else l[1]; n=(min(a,b),max(a,b))
        if a==b or n in mask or LineString([a,b]).distance(Point(v))>tol: continue
        m=mask.pop(k); del mask[l]; mask[n]=m; at[a].discard(k); at[b].discard(l); at[a].add(n); at[b].add(n); at[v]=set()
    return [[(*a,*b) for (a,b),m in mask.items() if m>>p&1 and a[1]!=b[1]] for p in range(3)]
def draw(E):
    m=np.zeros((VH,W),int)
    for p in range(3):
        q=np.zeros((VH,W+1),int)
        for x0,y0,x1,y1 in E[p]:
            if y0>y1: x0,y0,x1,y1=x1,y1,x0,y0
            for y in range(y0+1,y1+1): q[y,min(W,round(x0+(x1-x0)*(y-y0)/(y1-y0)))]^=1
        m|=(np.cumsum(q,1)[:,:W]&1)<<p
    return m
def pack(frames):
    body=b''; off=[]
    for E in frames:
        off.append(len(frames)*4+len(body)); a=np.array([e for p in E for e in p]).reshape(-1,4); x=a[:,[0,2]]; y=a[:,[1,3]]; h=[y.min(),y.max(),x.min()>>4,x.max()>>4] if len(a) else [0,1,0,0]
        body+=np.array(h+[len(p) for p in E],'>u2').tobytes()+a.astype('>i2').tobytes()
    return np.array(off,'>u4').tobytes()+body
# ---------------------------------------------------------------- the reindeer
def cap(a,b,r0,r1=None,q=1):
    r1=r0 if r1 is None else r1; return unary_union([Point(a).buffer(r0,q),Point(b).buffer(r1,q)]).convex_hull
def ell(x,y,a,b,q=2): return AF.scale(Point(x,y).buffer(1,q),a,b)
def deer(ph,L,legs,grow=0,yb=170,sc=1.):
    """ph 0..1; L barrel length; legs: list of place 0..1 along the body, near?; the last `grow` of them come out of the body"""
    X0=160-(L+52)/2+14; bob=3.2*math.sin(2*math.pi*ph*2); y=yb-68+bob; st=[]; hipy=y+8
    def leg(u,near,i,k):
        p=(ph+u*1.37+(0 if near else .43))%1; a=2*math.pi*p; x=X0+6+u*(L-8); sw=22*math.cos(a); lift=15*max(0,math.sin(a)); f=(x+sw,yb-2-lift); f=(x+(f[0]-x)*k,hipy+14+(f[1]-hipy-14)*k)
        h=(x,hipy); kn=((h[0]+f[0])/2+(7 if u>.45 else -7)*(1+.5*max(0,math.sin(a))),(h[1]+f[1])/2-2); c=2 if near else 1
        return [(cap(h,kn,8.5 if u<.1 else 7,3.6),c),(cap(kn,f,3.2,2.4),c),(Polygon([(f[0]-3,f[1]+3.5),(f[0]-2,f[1]-2),(f[0]+3,f[1]-2),(f[0]+6,f[1]+3.5)]),7)]
    n=len(legs)
    for i,(u,near) in enumerate(legs):
        if not near: st+=leg(u,0,i,1 if i<n-grow[0] else grow[1])
    nb=X0+L; hx,hy=nb+31,y-47+2.5*math.sin(2*math.pi*ph*2+1)
    ant=lambda ox,c: [(unary_union([LineString([(hx-2+ox,hy-7),(hx-10+ox,hy-24),(hx-7+ox,hy-42)]).buffer(1.7,1),LineString([(hx-9+ox,hy-20),(hx+3+ox,hy-32)]).buffer(1.6,1),LineString([(hx-10+ox,hy-25),(hx-22+ox,hy-33)]).buffer(1.6,1),LineString([(hx-8+ox,hy-34),(hx+2+ox,hy-46)]).buffer(1.5,1)]),c)]
    st+=ant(7,1)
    trunk=unary_union([ell(X0+4,y,17,17),cap((X0+4,y+1),(nb-8,y+1),15.5,16.5,3),ell(nb-4,y-1,17,18)]); st+=[(ell(X0-14,y-10,8,5,2),3),(trunk,2),(unary_union([cap((X0+14,y+12),(nb-10,y+13),4.5)]),3)]
    st+=[(unary_union([cap((nb-2,y-6),(hx-3,hy+3),13,7.5,3)]),2),(cap((nb+7,y+4),(hx,hy+10),4.5,3.5),3)]
    st+=[(cap((nb-9,y-17),(nb+13,y+4),2.6),5),(ell(nb+13,y+7,4.4,4.4,2),6)]
    sx=X0+L*.18; e=X0+L*.78; st+=[(Polygon([(sx,y-17),(e,y-18),(e+2,y+5),(sx-2,y+5)]).intersection(trunk),5),(Polygon([(sx-1.6,y+1),(e+1.6,y+1),(e+2,y+5),(sx-2,y+5)]).intersection(trunk),6)]
    st+=[(ell(hx-13,hy-6,8,3.6,2),2)]+[(unary_union([ell(hx,hy,10,8.5,3),cap((hx+2,hy+1),(hx+17,hy+7),7.5,5.2)]),2),(cap((hx+10,hy+9),(hx+17,hy+10),3,2.6),3),(ell(hx+21.5,hy+5,5,5,3),5),(ell(hx+4,hy-2,2.2,2.6,2),7)]+ant(0,4)
    for i,(u,near) in enumerate(legs):
        if near: st+=leg(u,1,i,1 if i<n-grow[0] else grow[1])
    return [(AF.scale(p,sc,sc,origin=(160,yb)) if sc!=1 else p,c) for p,c in st]
def deerframes():
    N=12; pl=lambda us:[(u,i%2) for i,u in enumerate(us)]
    A=[(0,0),(1,0),(0,1),(1,1),(.52,1)]; B=[(0,0),(1,0),(0,1),(1,1),(.35,0),(.68,0),(.35,1),(.68,1)]
    C=[(0,0),(1,0),(0,1),(1,1)]+[(k/6,n) for k in range(1,6) for n in (0,1)]; F=[]
    for i in range(N): F.append(deer(i/N,72,A,(0,1)))
    for i in range(N): u=(i+1)/N; e=u*u*(3-2*u); F.append(deer(i/N,72+28*e,B,(4,e)))
    for i in range(N): F.append(deer(i/N,100,B,(0,1)))
    for i in range(N): u=(i+1)/N; e=u*u*(3-2*u); F.append(deer(i/N,100+94*e,C,(10,e)))
    for i in range(N): F.append(deer(i/N,194,C,(0,1)))
    return F
# ---------------------------------------------------------------- the present
TILT=math.radians(24); D=7.2; FL=355
def proj(p,oy=0):
    x,y,z=p; c,s=math.cos(TILT),math.sin(TILT); y,z=y*c-z*s,y*s+z*c; z=D-z; f=FL/z; return (160+x*f,112-y*f+oy)
def quad(P,oy=0): return Polygon([proj(p,oy) for p in P])
def boxy(a,s,yb,hw=1,h=1.35,part='all',oy=0,ribbon=1):
    """walls of a box standing at height yb (centre axis), turned by a. part: back (seen from inside), front, top"""
    out=[]; hw*=s; h*=s; r=.2*s
    cs=[(math.cos(a+k*math.pi/2),math.sin(a+k*math.pi/2)) for k in range(4)]
    for k,(c,sn_) in enumerate(cs):
        n=(sn_,c); t=(c,-sn_)      # outward normal (x,z), tangent
        pt=lambda u,y:(n[0]*hw+t[0]*u,yb+y,n[1]*hw+t[1]*u); q=quad([pt(-hw,0),pt(hw,0),pt(hw,h),pt(-hw,h)],oy); front=q.exterior.is_ccw==False
        A=[proj(pt(-hw,0),oy),proj(pt(hw,0),oy),proj(pt(hw,h),oy)]; front=(A[1][0]-A[0][0])*(A[2][1]-A[0][1])-(A[1][1]-A[0][1])*(A[2][0]-A[0][0])<0
        if part=='back' and not front: out.append((q,6))
        if part in ('front','all') and front:
            l=n[0]*-.6+n[1]*.8; out.append((q,1 if l>.72 else 2 if l>.1 else 3))
            if ribbon: out.append((quad([pt(-r,0),pt(r,0),pt(r,h),pt(-r,h)],oy),4 if l>.1 else 5))
    if part in ('top','all'):
        co=[(cs[0][1]*hw*i+cs[0][0]*hw*j,cs[0][0]*hw*i-cs[0][1]*hw*j) for i,j in ((1,1),(1,-1),(-1,-1),(-1,1))]; out.append((Polygon([proj((x,yb+h,z),oy) for x,z in co]),1))
        if ribbon:
            ax=lambda u,v:(cs[0][1]*u+cs[0][0]*v,yb+h,cs[0][0]*u-cs[0][1]*v)
            for f in (lambda u,v:ax(u,v),lambda u,v:ax(v,u)): out.append((Polygon([proj(f(*q),oy) for q in ((-hw,-r),(hw,-r),(hw,r),(-hw,r))]),4))
    return out
def bow(a,s,y,oy=0):
    out=[]; c,sn_=math.cos(a+.78),math.sin(a+.78)
    for sg in (1,-1):
        P=[(0,0),(.32,.36),(.62,.34),(.6,.05)]; q=Polygon([proj((c*u*sg*s,y+v*s,-sn_*u*sg*s),oy) for u,v in P]); out.append((sg*sn_,q))
    out.sort(key=lambda z:z[0]); return [(q.buffer(.8,1),4 if i else 5) for i,(_,q) in enumerate(out)]+[(Point(proj((0,y+.08*s,0),oy)).buffer(5.*s,2),4)]
def lid(a,s,y,oy=0): return boxy(a,s,y,1.1,.34,'all',oy)+bow(a,s,y+.34*s,oy)
def ez(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def term(a,s,yb,k):
    """a little grey monitor with a prompt on it"""
    out=[]; hw=.95*s; h=1.3*s; d=.6*s; c,sn_=math.cos(a),math.sin(a); P=lambda x,y,z:proj((c*x+sn_*z,yb+y,-sn_*x+c*z))
    F=[([(-hw,0,d),(hw,0,d),(hw,h,d),(-hw,h,d)],7),([(hw,0,d),(hw,0,-d),(hw,h,-d),(hw,h,d)],5),([(-hw,0,-d),(-hw,0,d),(-hw,h,d),(-hw,h,-d)],5),([(-hw,h,d),(hw,h,d),(hw,h,-d),(-hw,h,-d)],4)]
    for f,col in F:
        q=[P(*p) for p in f]
        if (q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[1][1]-q[0][1])*(q[2][0]-q[0][0])<0: out.append((Polygon(q),col))
    fl=lambda x0,y0,x1,y1:[(x0*s,y0*s,d),(x1*s,y0*s,d),(x1*s,y1*s,d),(x0*s,y1*s,d)]; G=lambda r,cc:out.append((Polygon([P(*p) for p in r]),cc))
    if math.cos(a)>.15:
        G(fl(-.78,.25,.78,1.15),6); G([(-.62*s,.98*s,d),(-.62*s,.86*s,d),(-.46*s,.76*s,d),(-.62*s,.66*s,d),(-.62*s,.54*s,d),(-.3*s,.76*s,d)],4)
        for i,(x0,x1) in enumerate(((-.12,.16),(.24,.6))): k>i and G(fl(x0,.68,x1,.84),4)
        k>2 and G(fl(-.62,.36,-.2,.47),4); k%2 and G(fl(-.1,.34,.04,.49),7); G(fl(.62,.08,.76,.17),1)
    return out
def giftframes():
    F=[]; N=90; Y=-.72
    def cyc(u,last):
        a=.35+u*math.pi/2*2; st=[]; up=ez((u-.26)/.3); drop=ez((u-.52)/.34)**1.5*300; ri=ez((u-.40)/.28); gr=ez((u-.55)/.45); hop=abs(math.sin(u*math.pi*8))*.09*(u<.25)*2
        ins=.5+.5*gr; iy=Y+.08+ri*1.25*(1-gr)+(0)*gr
        inner=(boxy(a,ins,iy)+lid(a,ins,iy+1.35*ins)) if not last else term((1-ez((u-.5)/.5))*2.6+0*u,ins*1.12,iy,int(max(0,(u-.8)*20)))
        if u<.27: return boxy(a,1,Y+hop,part='front')+lid(a,1,Y+1.35+hop)
        out=boxy(a,1,Y,part='back',oy=drop)+inner
        if drop<298: out+=boxy(a,1,Y,part='front',oy=drop) if ri<.98 or drop>0 else []
        return out+lid(a,1,Y+1.35+up*3.9)
    for i in range(N): F.append(cyc(i/N,0))
    for i in range(24,N): F.append(cyc(i/N,1))
    for i in range(24): F.append(term(.22*math.sin(i/24*2*math.pi),1.12,Y+.08,4+(i//6)%2))
    return F
def build(n,DATA,lz):
    from PIL import Image
    F=dict(deer=deerframes,gift=giftframes)[n](); E=[edges(f,1.6 if n=='deer' else 1.) for f in F]; b=pack(E); (DATA/f'{n}.bin').write_bytes(lz(b)); c=[len(e[0])+len(e[1])+len(e[2]) for e in E]; print(n,len(F),'frames, edges',min(c),sum(c)//len(c),max(c),'raw',len(b))
    P=dict(deer=[0x237,0x421,0xa64,0xeca,0xfd9,0xd12,0xfc3,0x210],gift=[0x113,0xe33,0xb12,0x701,0xfd6,0xb82,0x034,0xeed])[n]; pal=np.array([[(p>>8)*17,(p>>4&15)*17,(p&15)*17] for p in P],np.uint8); k=[int(i) for i in np.linspace(0,len(F)-1,20)]
    S=np.concatenate([np.concatenate([pal[draw(E[i])] for i in k[r*5:r*5+5]],1) for r in range(4)]); Image.fromarray(S).save(DATA/f'../art/ocs/{n}.png')
    return {f'#{n.upper()}RAW':len(b)}
if __name__=='__main__':
    import gen
    for n in sys.argv[1:]: print(build(n,gen.DATA,gen.lz))
