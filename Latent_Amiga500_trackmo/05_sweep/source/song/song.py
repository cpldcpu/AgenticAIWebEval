"""SWEEP soundtrack, "Four Strokes": 104 bars, 125 BPM, D minor. Synthesised here; -> data/snd0.bin, data/snd1.bin, src/song.h"""
from pathlib import Path
import numpy as np
from scipy.signal import lfilter,butter
H=Path(__file__).resolve().parents[1]; CLK=3546895; rng=np.random.default_rng(7); T=2*np.pi
pcm=bytearray(4); INS=[]; NAMES={}
def per(rate): return round(CLK/rate)
def add(name,x,loop=None,gain=1,kick=0):
    x=np.asarray(x,float); x=x/np.abs(x).max()*gain
    if loop is None: n=min(len(x),160); x[-n:]*=np.linspace(1,0,n)
    x=x[:len(x)//2*2]; off=len(pcm); d=rng.random(len(x))-.5
    pcm.extend(np.clip(np.round(x*126+d*.6),-127,127).astype(np.int8).tobytes())
    INS.append((off,off+loop[0] if loop else 0,len(x)//2,loop[1]//2 if loop else 2,kick)); NAMES[name]=len(INS)
def env(n,r,d): return np.exp(-np.arange(n)/r/d)
def lp(x,f,r,o=2): b,a=butter(o,min(f/(r/2),.98)); return lfilter(b,a,x)
def hp(x,f,r,o=2): b,a=butter(o,f/(r/2),'high'); return lfilter(b,a,x)
def svf(x,fc,q,r):
    """resonant low-pass with a moving cutoff"""
    lo=bd=0.; y=np.empty(len(x))
    for i in range(len(x)):
        f=2*np.sin(np.pi*min(fc[i],r/6.5)/r); lo+=f*bd; bd+=f*(x[i]-lo-q*bd); y[i]=lo
    return y
def saw(ph): return 2*(ph%1)-1
R=CLK/214                                    # drums: period 214
def kickw(s=.26):
    n=int(R*s); t=np.arange(n)/R; f=47+150*np.exp(-t*38)+300*np.exp(-t*240); return np.tanh(1.9*np.sin(T*np.cumsum(f)/R)*np.exp(-t*7.5))+.25*rng.normal(size=n)*np.exp(-t*420)
def hatw(s,d): n=int(R*s); return hp(rng.normal(size=n),5200,R,4)*env(n,R,d)
def snarew():
    n=int(R*.24); t=np.arange(n)/R; x=hp(rng.normal(size=n),1300,R)*(np.exp(-t*17)+.7*np.exp(-np.abs(t-.011)*500)+.6*np.exp(-np.abs(t-.022)*500)); return .8*x/np.abs(x).max()+.55*np.sin(T*(185*t+6*(1-np.exp(-40*t))))*np.exp(-t*24)
def broom(up):
    n=int(R*.3); t=np.arange(n)/n; x=rng.normal(size=n); y=svf(x,1500+4200*(t if up else 1-t),.7,R); y=hp(y,900,R); return y*np.sin(np.pi*np.clip(t,0,1)**.6)**1.5*(1+.35*np.sin(T*38*t))
k=kickw(); h=hatw(.05,.014); kh=k.copy(); kh[:len(h)]+=.33*h/np.abs(h).max()
add('kick',k,kick=1); add('kickh',kh,kick=1); add('snare',snarew()); add('hat',h); add('ohat',hatw(.2,.07))
add('shu',broom(1),gain=.8); add('shh',broom(0),gain=.8)
n=int(R*.9); t=np.arange(n)/R; add('crash',hp(rng.normal(size=n),2600,R)*np.exp(-t*4.2)+.3*hp(rng.normal(size=n),6000,R)*np.exp(-t*9),gain=.8)
RL=8287                                      # period 428: riser, two bars long when played at 8.3 kHz? one bar
n=int(RL*1.9); t=np.arange(n)/n; add('rise',svf(rng.normal(size=n),250+3000*t**2,.45,RL)*t**1.7,gain=.8)
RB=CLK/320                                   # tonal instruments: root at period 320
def bass(open_,d):
    n=int(RB*.42); f=36.708*2; t=np.arange(n)/RB; x=.65*saw(f*t)+.35*saw(f*1.004*t+.3)+.7*np.sin(T*f/2*2*t)*0
    y=svf(x,130+open_*np.exp(-t*d),.42,RB); return np.tanh(1.5*(y/np.abs(y).max()+.5*np.sin(T*f*t)*np.exp(-t*1.2)))*np.minimum(1,t*400)
add('bass',bass(1700,13)); add('acid',bass(3600,8))
def f0(m): return 440*2**((m-69)/12)
def chord(notes,s,a,b,d,atk):
    n=int(RB*s); t=np.arange(n)/RB; x=np.zeros(n)
    for m in notes:
        for det in (-.0045,0,.005): x+=saw(f0(m)*(1+det)*t+rng.random())
    return svf(x,a+b*np.exp(-t*d),.6,RB)*np.minimum(1,t/atk)
CH={'m':[50,57,60,65],'M':[50,57,62,66]}        # D-rooted: minor 7 and major, open voicings, no semitones inside
for q in 'mM':
    x=chord(CH[q],.62,500,5200,7,.002); add('stab'+q,x*env(len(x),RB,.24))
    # pad: one beat loop (24 fields), partials snapped to whole cycles in the loop so it is seamless
    L=5320; tt=np.arange(L)/L; x=np.zeros(L); dur=L/RB
    for m in CH[q]:
        for det in (-.35,.4):
            c=round(f0(m)*dur+det); ph=rng.random()*T
            for z in range(1,13): 
                if c*z<L*.45: x+=np.sin(T*c*z*tt+ph*z)/z/(1+(c*z/dur/1900)**2)
    add('pad'+q,x,loop=(0,L))
def pluck(m,r):
    n=int(r*.32); t=np.arange(n)/r; f=f0(m); return (np.sin(T*f*t+2.2*np.exp(-t*22)*np.sin(T*f*2*t))+.35*np.sin(T*f*2*t)*np.exp(-t*9)+.25*np.sin(T*f*5*t)*np.exp(-t*22))*np.exp(-t*7.5)*np.minimum(1,t*900)
add('pluck',pluck(74,RB*2)); add('pluckh',pluck(86,CLK/200))
W=np.arange(28)/28; one=np.sin(T*W)+.42*np.sin(2*T*W+.4)+.3*np.sin(3*T*W)+.12*np.sin(5*T*W)
add('lead',np.concatenate([np.tile(one,4)*np.linspace(.2,1,112),np.tile(one,4)]),loop=(112,112),gain=.85,kick=2)          # 2: the replayer gives it vibrato
# ---------------------------------------------------------------- score
BARS=104; cells=[[[0,255,0] for _ in range(4)] for _ in range(BARS*16+4)]
ROOT={'bass':38,'acid':38,'stabm':50,'stabM':50,'padm':50,'padM':50,'pluck':74,'lead':None}
def pr(ins,m):
    if ins=='lead': return round(CLK/(28*f0(m-12)))
    if ins=='pluck': return round(160*2**((74-m)/12))
    if ins=='pluckh': return round(200*2**((86-m)/12))
    return round(320*2**((ROOT[ins]-m)/12))
def play(c,row,ins,vol,m=None):
    if ins=='pluck' and m>78: ins='pluckh'
    p=per(R) if m is None else pr(ins,m)
    if ins=='rise': p=428
    assert 124<=p<=1000,(ins,m,p); cells[row][c]=[NAMES[ins],vol,p]
def setv(c,row,v): 
    if cells[row][c][0]==0: cells[row][c][1]=v
# Harmony: every section starts its own progression. chord: (bass root, quality, transpose from D)
Dm,Gm,Am,Bb,F_,C_=(38,'m',0),(43,'m',5),(45,'m',7),(34,'M',-4),(41,'M',3),(36,'M',-2)
A=[Dm,Bb,F_,C_]; B_=[Gm,Am,Bb,C_]; TR=[Gm,Bb,C_]
# The theme, written out: (row, note). A1 asks, A2 answers; B1 and B2 climb; T hands over
TUNE={'A1':[[(0,74),(3,77),(6,79),(10,77),(12,74)],[(0,70),(6,72),(8,74)],[(0,72),(3,74),(6,77),(10,74),(12,72)],[(0,76),(6,74),(8,72)]],
 'A2':[[(0,74),(3,77),(6,79),(10,77),(12,74)],[(0,77),(6,74),(8,70)],[(0,69),(3,72),(6,77),(10,74),(12,72)],[(0,72),(4,74),(8,76)]],
 'B1':[[(0,79),(3,77),(6,74),(10,77)],[(0,76),(6,72),(8,76)],[(0,77),(3,74),(6,70),(10,74)],[(0,76),(4,79),(8,76),(12,72)]],
 'B2':[[(0,74),(3,77),(6,79),(10,82)],[(0,81),(6,79),(8,76)],[(0,77),(6,74),(8,77)],[(0,79),(8,76)]],
 'T':[[(0,74),(6,70),(8,74)],[(0,77),(6,74),(8,77)],[(0,79),(8,76)]],'L':[[(0,77),(6,74),(8,77)],[(0,79),(8,76)]],
 'E':[[(0,77),(6,79),(8,77)],[(0,74)]]}
HARM={'A1':A,'A2':A,'B1':B_,'B2':B_,'T':TR,'L':[Bb,C_],'E':[Dm,Dm]}
FORM=[(4,'A1'),(8,'L'),(10,'A1 A2'),(18,'A1 A2'),(26,'T'),(29,'A1 B1'),(37,'A1 L'),(43,'T'),(46,'A2 B2'),(54,'A1 A2'),(62,'T'),(65,'A1 B2 L'),(75,'T'),(78,'A1 A2 B2'),(90,'T'),(93,'A1 A2 E')]
PLAN={}; LAST=set()
for (a,parts),(z,_) in zip(FORM,FORM[1:]+[(103,'')]):
    k=[(p,i) for p in parts.split() for i in range(len(TUNE[p]))]; assert len(k)==z-a,(a,len(k),z-a); LAST.add(z-1)
    for i,x in enumerate(k): PLAN[a+i]=x
def harmony(b): p,i=PLAN[b]; return HARM[p][i]
def drums(b,lvl):
    r=b*16
    for i in range(16):
        if lvl>=2 and i in (0,4,8,12) and not (lvl==2 and i in(4,12)): play(0,r+i,'kickh' if lvl>2 else 'kick',60)
        if lvl>=3 and i in (4,12): play(0,r+i,'snare',62)
        elif lvl>=4 and i in (2,6,10,14): play(0,r+i,'ohat',46)
        elif lvl>=3 and i%2==0 and i%4: play(0,r+i,'hat',44)
        elif lvl>=4 and i in (3,7,11,15): play(0,r+i,'hat',26)
        elif lvl==1 and i in (0,8): play(0,r+i,'shu' if i==0 else 'shh',34)
    if lvl>=4 and b in LAST: play(0,r+13,'snare',34); play(0,r+15,'snare',46); play(0,r+14,'kick',55)
    if lvl>=4: play(0,r+(10 if b%2 else 7),'kick',54)
def bassl(b,ins,v,style):
    root,q,_=harmony(b); r=b*16
    pat={0:[(0,0),(6,0),(8,12),(14,7)],1:[(0,0),(2,0),(3,12),(6,0),(8,0),(10,12),(11,0),(14,7)],2:[(i,[0,12,0,7][i//2%4]) for i in range(0,16,2)]}[style]
    for i,o in pat: 
        m=root+o; m-=12*(m>50); play(1,r+i,ins,v*7//8,m)
def chords(b,kind,v,style=0):
    _,q,tr=harmony(b); r=b*16
    if kind=='pad': play(2,r,'pad'+q,v,50+tr)
    else:
        for i in ((0,3,6,10,13) if style==0 else (2,6,10,14)): play(2,r+i,'stab'+q,v if i in(0,6,2,10) else v*2//3,50+tr)
def melody(b,v,ins='pluck',up=0):
    r=b*16; p,k=PLAN[b]; t=TUNE[p][k]
    for n,(i,m) in enumerate(t):
        end=t[n+1][0] if n+1<len(t) else 16; play(3,r+i,ins,v if i%4==0 else v*7//8,m+up)
        if ins=='pluck' and i+4<=end and i+3<16 and end-i>=5: play(3,r+i+3,ins,v//3,m+up)     # an echo, only into silence
        if ins=='lead':                       # hold, then let go before the next note
            for z in range(2,end-i): setv(3,r+i+z,max(v-z*v//12,v//4))
def arp(b,v):
    _,q,tr=harmony(b); r=b*16; n=sorted(x+12*((79-x)//12) for x in {(x+tr)%12+60 for x in CH[q]})      # the chord, closed, below G5
    n=n+[n[0]+12]
    for i in range(16): play(3,r+i,'pluck',[v,v//3,v*2//3,v//3][i%4],n[[0,1,2,3,2,1,2,3][i%8] if len(n)>3 else i%len(n)])
for b in range(BARS):
    r=b*16
    if b<4:                                  # a point: the dot lands on every beat
        for i in range(0,16,4):
            if (b*4+i//4)<14: play(3,r+i,'pluck',50 if i==0 else 30,[74,69,72,65][(b+i//4)%4]); play(3,r+i+2,'pluck',12,[74,69,72,65][(b+i//4)%4])
        if b==3: play(0,r,'rise',34)
    elif b<8: drums(b,1); chords(b,'pad',30); melody(b,40); 
    elif b<10: drums(b,2); chords(b,'pad',34); bassl(b,'bass',50,0); arp(b,34)
    elif b<18: drums(b,[2,3,3,4][(b-10)//2]); chords(b,'pad',32) if b<14 else chords(b,'stab',34); bassl(b,'bass',54,0 if b<14 else 1); arp(b,30) if b<14 else melody(b,46)
    elif b<26: drums(b,4); bassl(b,'bass',56,1); chords(b,'stab',36); melody(b,48)
    elif b<29: drums(b,1); chords(b,'pad',38); (play(3,r,'rise',40) if b==28 else melody(b,40))
    elif b<37: drums(b,4); bassl(b,'acid',54,2); chords(b,'stab',36,1); melody(b,38,'lead')
    elif b<43: drums(b,4); bassl(b,'acid',52,1); chords(b,'pad',36); arp(b,42)
    elif b<46: drums(b,1); chords(b,'pad',38); (play(3,r,'rise',40) if b==45 else melody(b,40))
    elif b<54: drums(b,4); bassl(b,'bass',58,1); chords(b,'stab',38); melody(b,40,'lead')
    elif b<62: drums(b,4); bassl(b,'acid',54,2); chords(b,'stab',36,1); arp(b,42) if b<58 else melody(b,50)
    elif b<65: drums(b,1); chords(b,'pad',38); (play(3,r,'rise',40) if b==64 else melody(b,40))
    elif b<75: drums(b,4); bassl(b,'acid',56,2 if b<70 else 1); chords(b,'stab',38); melody(b,42,'lead')
    elif b<78: drums(b,1); chords(b,'pad',38); (play(3,r,'rise',40) if b==77 else melody(b,40))
    elif b<80: drums(b,2); chords(b,'pad',38); bassl(b,'bass',54,0); melody(b,40)
    elif b<90: drums(b,4); bassl(b,'bass',58,1); chords(b,'pad',42); melody(b,42,'lead') if b>=82 else melody(b,48)
    elif b<93: drums(b,1); chords(b,'pad',36); melody(b,38)
    elif b<99: drums(b,2 if b<97 else 1); chords(b,'pad',32); bassl(b,'bass',46,0); arp(b,28)
    elif b<103: chords(b,'pad',28-(b-99)*6); melody(b,34-(b-99)*4)
    else: play(3,r,'pluck',40,74); play(3,r+6,'pluck',14,74); setv(2,r,0); setv(0,r,0); setv(1,r,0); setv(3,r+12,0)
    if b in (4,8,10,18,29,46,54,65,78,37): play(0,r,'crash' if b in(4,) else 'kick',60); play(3,r,'crash',44)
    if b in (26,43,62,75,90): play(0,r,'crash',56); setv(1,r+2,0)
    if b in (18,29,46,65,78): pass
for b in (26,43,62,75,90): cells[b*16][1]=[0,0,0]
cells=cells[:BARS*16+4]
order=['pluck','pluckh','rise','padm','padM','shu','shh','crash']; order+=[n for n in NAMES if n not in order]
new=bytearray(4); split=0
for n in order:
    i=NAMES[n]-1; off,lo,ln,ll,kk=INS[i]; d=len(new)-off; new+=pcm[off:off+ln*2]; INS[i]=(off+d,lo+d if lo else 0,ln,ll,kk)
    if n=='rise': split=len(new)
pcm=new; (H/'data/snd0.bin').write_bytes(bytes(pcm[:split])); (H/'data/snd1.bin').write_bytes(bytes(pcm[split:]))
o='// generated by song/song.py\nstatic const Ins ins[]={'+','.join('{%d,%d,%d,%d,%d,0}'%i for i in INS)+'};\nstatic const Cell song[]={'+','.join('{%d,%d,%d}'%tuple(c) for r in cells for c in r)+'};\n'
(H/'src/song.h').write_text(o); (H/'data').mkdir(exist_ok=True); print('samples',len(pcm),NAMES)
