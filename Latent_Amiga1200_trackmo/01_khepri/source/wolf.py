# the two mazes: maps, camera paths, textures -> src/wolf_data.h
import numpy as np,os
from collections import deque
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+'/'
M1='''################
#......#.......#
#.####.#.#.###.#
#.#....#.#...#.#
#.#.##...###.#.#
#...#..#.....#.#
#.###.##.#.###.#
#.....#..#.....#
###.#...##.#.###
#...###.#..#...#
#.#.....#.##.#.#
#.#.###.#....#.#
#.#...#.##.###.#
#.###.#........#
#.......#.#.#..#
################'''.split('\n')
P1=[(1,1),(6,1),(6,3),(3,3),(3,5),(1,5),(1,7),(5,7),(7,8),(8,7),(8,5),(12,5),(12,3),(10,3),(10,1),(14,1),(14,7),(12,7),(12,9),(14,9),(14,13),(7,13),(7,14),(1,14),(1,9),(3,9),(3,7),(1,7)]
M2='''################
#....#.....#...#
#.##.#.###.#.#.#
#.#......#...#.#
#...##.#.###...#
###.##.#.....###
#......##.##...#
#.####....#..#.#
#.#....##...##.#
#...##....#....#
##.###.#.##.##.#
#......#......##
#.#.##...###...#
#.#..#.#...#.#.#
#...........#..#
################'''.split('\n')
P2=[(1,1),(4,1),(4,3),(6,3),(6,1),(10,1),(10,3),(12,3),(12,1),(14,1),(14,4),(12,4),(12,6),(14,6),(14,9),(11,9),(11,8),(9,8),(9,9),(6,9),(6,11),(3,11),(3,14),(7,14),(8,12),(8,11),(12,11),(14,12),(14,14),(13,14),(13,12),(12,11),(8,11),(8,9),(9,7),(6,7),(6,6),(3,6),(3,4),(1,4)]
def camera(M,pts,N):
    free=lambda x,y:M[y][x]=='.'
    def go(a,b):
        p={a:None};q=deque([a])
        while q:
            c=q.popleft()
            if c==b:break
            for d in((1,0),(-1,0),(0,1),(0,-1)):
                n=(c[0]+d[0],c[1]+d[1])
                if free(*n) and n not in p:p[n]=c;q.append(n)
        r=[];c=b
        while c:r.append(c);c=p[c]
        return r[::-1]
    for p in pts: assert free(*p),p
    P=[]
    for a,b in zip(pts,pts[1:]+pts[:1]): P+=go(a,b)[:-1]
    ch=1
    while ch:                                                                     # no turning back on the spot
        ch=0; Q=[]
        for p in P:
            if len(Q)>1 and Q[-2]==p:Q.pop();ch=1
            else:Q.append(p)
        P=Q
    P=np.array(P,float)+.5; n=len(P)
    t=np.linspace(0,n,N*8,endpoint=False); f=np.stack([np.interp(t,np.arange(n+1),np.r_[P[:,i],P[0,i]]) for i in(0,1)],1)
    k=int(N*8/n*.8); w=np.hanning(k*2+1);w/=w.sum(); s=np.stack([np.convolve(np.r_[f[-k:,i],f[:,i],f[:k,i]],w,'valid') for i in(0,1)],1)
    d=np.r_[0,np.cumsum(np.hypot(*(np.roll(s,-1,0)-s).T))]; L=d[-1]; at=np.linspace(0,L,N,endpoint=False); s=np.r_[s,s[:1]]; X=np.stack([np.interp(at,d,s[:,i]) for i in(0,1)],1)
    v=L/N; a,b=int(.48/v),int(.21/v); ah=np.roll(X,-a,0)-np.roll(X,b,0); A=np.unwrap(np.arctan2(ah[:,1],ah[:,0])); turns=round((A[-1]-A[0])/(2*np.pi)); ramp=np.arange(N)/N*turns*2*np.pi; q=A-ramp; w=np.hanning(37);w/=w.sum(); A=np.convolve(np.r_[q[-18:],q,q[:18]],w,'valid')+ramp
    for x,y in X:                                                                 # never closer than .2 to a wall
        for i in(-.2,.2):
            for j in(-.2,.2): assert free(int(x+i),int(y+j)),(x,y)
    G=np.array([[c=='#' for c in r] for r in M]); far=0                           # the longest view: walls of the second maze must hide 8 lines from the horizon
    for (x,y),a in zip(X[::2],A[::2]):
        for c in np.linspace(-.665,.665,33):
            dx,dy=np.cos(a)-np.sin(a)*c,np.sin(a)+np.cos(a)*c; t=np.arange(0,20,.02); g=G[np.clip((y+dy*t).astype(int),0,15),np.clip((x+dx*t).astype(int),0,15)]; far=max(far,t[g.argmax()])
    print(n,'cells, length %.1f, a field %.4f, fastest turn %.2f degrees, longest view %.1f'%(L,v,np.degrees(np.abs(np.diff(A)).max()),far)); return X,A
# which walls the 320 columns of a maze see, for every field: first column << 5 | 16 for a line y = const | the line's number; bit 15: the last one
def seen(M,X,A):
    G=np.array([[c=='#' for c in r] for r in M]); sine=np.round(np.sin(np.arange(1280)*2*np.pi/1024)*16384).clip(-16384,16384).astype(int); o=[]; most=0
    for (x,y),a in zip(X,A):
        px,py,an=round(x*4096)/4096,round(y*4096)/4096,(round(a/(2*np.pi)*65536)&65535)>>6; c,s=sine[an+256],sine[an]; i=np.arange(320); q=lambda a,b:(int(a)*b)>>14
        dx=(c+q(s,10900)+(-q(s,4360)*i>>6))+.01; dy=(s-q(c,10900)+(q(c,4360)*i>>6))+.01
        cx=np.full(320,int(px)); cy=np.full(320,int(py)); sx,sy=np.sign(dx).astype(int),np.sign(dy).astype(int); tx=((cx+(dx>0))-px)/dx; ty=((cy+(dy>0))-py)/dy; w=np.full(320,-1)
        while (w<0).any():
            go=w<0; h=tx<ty; m=go&h; cx[m]+=sx[m]; tx[m]+=abs(1/dx[m]); hit=m&G[cy,cx]; w[hit]=(cx+(dx<0))[hit]; m=go&~h; cy[m]+=sy[m]; ty[m]+=abs(1/dy[m]); hit=m&G[cy,cx]; w[hit]=(cy+(dy<0))[hit]+16
        e=np.r_[0,np.flatnonzero(w[1:]!=w[:-1])+1]; most=max(most,len(e)); v=e<<5|w[e]; v[-1]|=32768; o+=list(v)
    print('walls in view: %d words, at most %d'%(len(o),most)); return o
o='// made by wolf.py\n#pragma once\n'; ar=lambda n,t,a:('' if n.startswith('maze') else 'static ')+f'const {t} {n}[{len(a)}] = {{'+','.join(str(int(x)) for x in a)+'};\n'
for k,(M,P,N) in enumerate(((M1,P1,1152),(M2,P2,1728))):
    X,A=camera(M,P,N); o+=ar(f'maze{k+1}','u8',[c=='#' for r in M for c in r]); o+=ar(f'path{k+1}','u16',[v for (x,y),a in zip(X,A) for v in (round(x*4096),round(y*4096),round(a/(2*np.pi)*65536)&65535)]); o+=ar(f'seen{k+1}','u16',seen(M,X,A))
# ---- the first maze: textures of 8 x 14 texels for two sides, rows 0-13 from top to bottom
def tex(side):
    T=np.zeros((14,8,3)); r=np.random.default_rng(3)
    for y in range(14):
        for x in range(8):
            row=y//3; sh=(row&1)*2; bx=(x+sh)%4; by=y%3; c=np.array([92,112,168.])*(1+.10*np.sin((x+sh)//4*9+row*5)+r.uniform(-.05,.05))
            if by==2 or bx==3: c=np.array([26,28,58.])
            elif by==0: c=c*1.35+8
            if bx==0 and by<2: c=c*1.12
            if 6<=y<8: c=np.array([255,150,40.]) if (x+(y&1))%4<2 else np.array([150,46,20.])
            if y in(5,8): c=np.array([44,34,48.])
            if y in(0,13): c=np.array([120,96,86.])*(1.2 if y==0 else .7)
            T[y,x]=c
    return T*(1.12 if side==0 else .58)
words=lambda q:[w for r,gg,b in q.clip(0,255).round().astype(int) for w in ((r>>4)<<8|(gg>>4)<<4|b>>4,(r&15)<<8|(gg&15)<<4|b&15)]
g=lambda v:v^(v>>1)
p=np.zeros((256,3))
for i in range(256):
    u=(i&1)|(i>>2&1)<<1|(i>>4&1)<<2; side=i>>6&1; gv=(i>>1&1)|(i>>3&1)<<1|(i>>5&1)<<2; half=i>>7; v=[k for k in range(8) if g(k)==gv][0]
    if v: y=v-1 if not half else 14-v; p[i]=tex(side)[y,u]
def ground(k):                                                                    # line k of 116 from the middle outwards, floor and ceiling
    a=k/115; return np.array([150,84,52.])*a**1.3+4*np.array([1,.8,1.4]),np.array([38,62,120.])*a**1.4+4*np.array([.6,.8,1.6])
for i in range(256):                                                              # before the Copper's first change: the colours of the line where a half begins
    if not i>>1&1 and not i>>3&1 and not i>>5&1: p[i]=ground(0)[0] if i>>7 else ground(115)[1]
o+=ar('pal_wolf','u16',words(p))
def w24(c,k):                                                                     # 24 bits, upper and lower nibbles; ordered dither for the last bit
    q=[int(min(255,np.floor(v+[.25,.75][(k>>1)&1]))) for v in c]; return (q[0]>>4)<<8|(q[1]>>4)<<4|q[2]>>4,(q[0]&15)<<8|(q[1]&15)<<4|q[2]&15
for n,i in(('floor_c',0),('ceil_c',1)): o+=ar(n,'u16',[w for k in range(116) for w in w24(ground(k)[i],k)])
# ---- the second maze: 16 x 16 texels a cell for the ground and the roof, tones for its walls. The rotator shows the same ground
SCARAB='''
kkkkkkkkkkkkkkkk
k.....oooo.....k
k....oOOOOo....k
k.g..oOOOOo..g.k
k.gg..oOOo..gg.k
k..g.bGGGGb.g..k
k..gbGGGGGGbg..k
k.wbbbbbbbbbbw.k
k.wGGgGbbGgGGw.k
kwbGggGbbGggGbwk
kgbGggGbbGggGbgk
kg.bGgGbbGgGb.gk
k..gbGgbbgGbg..k
k.gg..bbbb..gg.k
k.g..........g.k
kkkkkkkkkkkkkkkk'''.split()
LITTLE='kkkkkkkk k..oo..k kg.OO.gk k.gGGg.k kwGbbGwk kwGbbGwk kg.GG.gk k......k'.split()
KEY=dict(k=[9,11,24],o=[232,84,24],O=[255,206,96],g=[190,126,44],G=[255,206,110],b=[112,56,30],w=[34,128,138]); KEY['.']=[30,42,78]
T=np.array([[KEY[c] for c in r] for r in SCARAB],float); r=np.random.default_rng(4); T*=1+r.uniform(-.05,.05,(16,16,1)); yy,xx=np.mgrid[0:16,0:16]; T[(T==KEY['.']).all(2)]+=0
R=np.zeros((16,16,3))+[20,26,50]; edge=np.minimum.reduce([xx,yy,15-xx,15-yy]); R[edge==0]=[7,9,20]; R[edge==1]=[58,70,108]; R[edge==2]=[36,44,74]; R[edge==3]=[26,32,58]; core=np.hypot(xx-7.5,yy-7.5); R[core<4.6]=[66,34,28]; R[core<3.6]=[232,96,34]; R[core<2.1]=[255,220,140]
bits=lambda i:(sum((i>>(2*k)&1)<<k for k in range(4)),sum((i>>(2*k+1)&1)<<k for k in range(4)))
WALL=np.array([[17,17,34],[51,68,102],[119,136,170.]])                              # the same upper and lower nibbles: one Copper move sets them
def ground_pal(T,walls=None):
    q=np.array([T[15-v,u] for u,v in map(bits,range(256))],float)                 # v runs the other way
    if walls is not None:
        for k in range(3): q[241+k*4:244+k*4]=walls
    return words(q)
o+=ar('pal_ground','u16',ground_pal(T,WALL)); o+=ar('pal_roof','u16',ground_pal(R,WALL)); o+=ar('pal_turn','u16',ground_pal(T))
small=np.array([[KEY[c] for c in r] for r in LITTLE],float); q=np.zeros((256,3))
for i in range(256): u,v=bits(i); c=small[7-(v&7),u&7]; l=(i>>6)/3; q[i]=c*[.12,.15,.32]*(1-l)+np.clip(c*[1.45,1.25,1.],0,255)*l
o+=ar('pal_night','u16',words(q))
o+='static const s8 shade_of[2][128] = {'+','.join('{'+','.join(str(int(np.clip(round(8*(1-np.exp(-(h-(6,9)[s])/(34,62)[s]))*(1,.72)[s]),0,8))) for h in range(128))+'}' for s in(0,1))+'};\n'
open(D+'src/wolf_data.h','w').write(o)
m=Image.new('RGB',(1040,340)); [m.paste(Image.fromarray(np.tile(a.clip(0,255).astype('u1'),(n,n,1))).resize((336,336),0),(i*345,0)) for i,(a,n) in enumerate(((T,2),(R,2),(small,2)))]; m.save(D+'../check/tiles.png')
# ---- the third maze: the second one from its picture 768 on, walls of stone. Everything about them that does not touch pixels is worked out here: data/stone.bin.
# A picture: u16 bytes; u8 first line of the ground; u8 parts; parts {u8 strip, strips; u16 first row}; walls {u16 side << 15 | last << 14 | far << 13 | column; u16 columns;
# s32 half the height at the first column, s32 its step, 16 bits behind the point}; joints {x << 7 | course << 6 | width}, 0xffff
def stones(M,X,A,t0,t1,fall):
    S=seen(M,X,A); sine=np.round(np.sin(np.arange(1280)*2*np.pi/1024)*16384).clip(-16384,16384).astype(int); at=[0]+[i+1 for i,v in enumerate(S) if v&32768]; out=b''; most=0; H=116; tj=0
    for t in range(t0,t1):
        px,py,an=round(X[t][0]*4096),round(X[t][1]*4096),(round(A[t]/(2*np.pi)*65536)&65535)>>6; c,s=int(sine[an+256]),int(sine[an]); q=lambda a,b:(a*b)>>14
        dx0,dy0,ex,ey=c+q(s,10900),s-q(c,10900),-q(s,4360),q(c,4360); K=140 if t<fall else max(140*(1-((t-fall)/168)**2),.2)
        thick=min(16,(t-t0+1)/2); L=S[at[t]:at[t+1]]; W=b''; J=[]; low=1e9; stop=[H-12]*5
        L=[int(v) for v in L]
        for i,v in enumerate(L):
            a=v>>5&511; b=320 if v&32768 else L[i+1]>>5&511; yy=v>>4&1; d=((v&15)<<12)-(py if yy else px); d0,de,o0,oe,org=(dy0,ey,dx0,ex,px) if yy else (dx0,ex,dy0,ey,py)
            if d<0: d,d0,de=-d,-d0,-de
            d=max(d,64); D=lambda x:max(d0+de*x/64,8)/16384; hh=lambda x:K*D(x)*4096/d; h0=min(hh(a),30000); dh=(hh(b-1)-h0)/max(b-1-a,1); last=h0+dh*(b-1-a); low=min(low,h0,last)
            W+=int(yy<<15|(v&32768)>>1|(max(h0,last)<55)<<13|a).to_bytes(2,'big')+int(b-a).to_bytes(2,'big')+int(max(h0*65536,1)).to_bytes(4,'big')+int(dh*65536).to_bytes(4,'big',signed=True)
            for k in range(a>>6,((b-1)>>6)+1): stop[k]=min(stop[k],max(0,int(H-max(h0,last))))
            if a: J+=[(a,1,2),(a,0,2)]                                             # a corner
            P=lambda x:org+(o0+oe*x/64)/16384*d/D(x); pa,pb=P(a),P(b); up=1 if pb>pa else -1; j=int(np.floor(pa/1024) if up>0 else np.ceil(pa/1024)); was=None
            for _ in range(80):
                p=j*1024-org; den=(oe*d-p*de)/64; x=(p*d0-o0*d)/den if den else 1e9; seen_=x>=a-1
                if was is None: n0=j-up; p=n0*1024-org; den=(oe*d-p*de)/64; w0=(p*d0-o0*d)/den if den else a; was=w0 if a-400<w0<x else x-60
                if x<was or x>5000: break
                w=x-was; was=x
                if seen_ and x<b and w>=6: xi=max(int(x),a); wi=min(max(1,int(w*thick/256+.6)),b-xi); (wi>0) and J.append((xi,j&1,min(wi,40)))
                if x>=b: break
                j+=up
        first=12 if low<16 else int(min(low,100))&~3; parts=b''; np_=0; s_=0
        while s_<5:                                                               # strips side by side with about the same height go together
            e,f=s_+1,stop[s_]
            while e<5 and abs(stop[e]-f)<=12: f=min(f,stop[e]); e+=1
            parts+=bytes([s_,e-s_])+int(f).to_bytes(2,'big'); np_+=1; s_=e
        r=bytes([first,np_])+parts+W+b''.join((x<<7|p<<6|w).to_bytes(2,'big') for x,p,w in J)+b'\xff\xff'; r+=b'\0'*(-(len(r)+2)%4); out+=(len(r)+2).to_bytes(2,'big')+r; most=max(most,len(J)); tj+=len(J)
    open(D_+'data/stone.bin','wb').write(out); print('stones: %d bytes, joints %.1f a picture, at most %d'%(len(out),tj/(t1-t0),most))
D_=D; X,A=camera(M2,P2,1728); stones(M2,X,A,768,1728,1536)
