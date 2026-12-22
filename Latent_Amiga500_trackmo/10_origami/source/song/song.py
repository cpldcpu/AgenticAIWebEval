"""ORIGAMI soundtrack, "One Sheet": 63 bars, 125 BPM, sixteenths of 6 fields, D minor without its semitones (D F G A C).
Everything is synthesised here; -> data/snd0.raw (before the start), data/snd1.raw, src/song.h"""
from pathlib import Path
import sys, numpy as np
from scipy.signal import lfilter,butter
H=Path(__file__).resolve().parents[1]; CLK=3546895; rng=np.random.default_rng(3); T=2*np.pi
SND={}; ORDER=[]
def add(name,x,loop=None,gain=1,kick=0,fade=160):
    x=np.asarray(x,float); x=x/np.abs(x).max()*gain
    if loop is None: n=min(len(x),fade); x=x.copy(); x[-n:]*=np.linspace(1,0,n)
    x=x[:len(x)//2*2]; SND[name]=(np.clip(np.round(x*126+(rng.random(len(x))-.5)*.7),-127,127).astype(np.int8).tobytes(),loop,kick); ORDER.append(name)
def lp(x,f,r,o=2): b,a=butter(o,min(f/(r/2),.98)); return lfilter(b,a,x)
def hp(x,f,r,o=2): b,a=butter(o,min(f/(r/2),.98),'high'); return lfilter(b,a,x)
def bp(x,f1,f2,r): return hp(lp(x,f2,r),f1,r)
def f0(m): return 440*2**((m-69)/12)
def norm(x): return x/np.abs(x).max()
# ---------------------------------------------------------------- percussion, mixed into grooves of half a bar
RD=CLK/320; HALF=int(RD*48/49.92); ROWT=[0,6,12,18,24,30,36,42]
def tt(s): n=int(RD*s); return np.arange(n)/RD,n
def taiko(m=36,s=.42): t,n=tt(s); f=f0(m)*(1+.9*np.exp(-t*38)); return np.tanh(1.8*np.sin(T*np.cumsum(f)/RD)*np.exp(-t*7.5)+.5*lp(rng.normal(size=n),700,RD)*np.exp(-t*40))
def rim(): t,n=tt(.09); return np.sin(T*820*t)*np.exp(-t*75)+.7*np.sin(T*1240*t)*np.exp(-t*95)+.3*rng.normal(size=n)*np.exp(-t*220)
def paper(s=.12): t,n=tt(s); x=hp(rng.normal(size=n),2600,RD); g=np.abs(lp(rng.normal(size=n),70,RD)); return norm(x*(g/g.max())**1.3)*np.minimum(1,t/.004)*np.exp(-t*16)
def clap(): t,n=tt(.17); return norm(bp(rng.normal(size=n),900,3800,RD))*(np.exp(-t*30)+.8*np.exp(-np.abs(t-.012)*320))
def bell(): t,n=tt(.3); return sum(np.sin(T*f*t)*np.exp(-t*k) for f,k in ((2093,12),(3322,16),(5180,24)))
KIT={'K':(taiko,.9),'k':(lambda:taiko(43,.24),.5),'r':(rim,.5),'p':(paper,.42),'P':(lambda:paper(.24),.6),'c':(clap,.55),'b':(bell,.2)}
KICKS={}
def groove(name,rows,gain=1):
    x=np.zeros(HALF+4000)
    for i,cell in enumerate(rows):
        for c in cell:
            if c=='.': continue
            y,v=KIT[c][0](),KIT[c][1]; a=int(RD*ROWT[i]/49.92); y=y[:len(x)-a]; x[a:a+len(y)]+=y*v*(1 if i%2==0 else .85)
    x=np.tanh(x[:HALF-40]*1.1); add(name,x,gain=gain); KICKS[name]=[i for i,c in enumerate(rows) if 'K' in c]
groove('fold',['p','.','.','p','r','.','p','.'],.75)
groove('step',['K','.','p','.','r','.','p','r'],.95)
groove('run',['K','p','rp','p','cK','p','k','rp'])
groove('fill',['K','k','rk','k','cK','k','ck','K'])
groove('boom',['K','.','.','.','.','.','P','.'])
# ---------------------------------------------------------------- tonal
RC=CLK/428; RB=CLK/320
def bass():
    """a plucked double bass"""
    n=int(RC*.55); t=np.arange(n)/RC; f=f0(38)*(1+.02*np.exp(-t*24)); p=T*np.cumsum(f)/RC; x=np.sin(p)*np.exp(-t*2.2)+.7*np.sin(2*p+.3)*np.exp(-t*4.5)+.4*np.sin(3*p)*np.exp(-t*8)+.25*np.sin(4*p)*np.exp(-t*12)
    return np.tanh(1.6*(x+.25*norm(bp(rng.normal(size=n),300,1500,RC))*np.exp(-t*90)))*np.minimum(1,t*400)
add('bass',bass())
CH={'m':[50,57,60,65],'M':[50,57,64,69]}       # on D: minor seventh; major with the ninth; dominant seventh. No semitones inside
def string(m,s,r,bright=.5,seed=1):
    """a plucked string: noise in a loop that loses its highs"""
    n=int(r*s); P=r/f0(m); N=int(P); fr=P-N; g=np.random.default_rng(seed); b=g.uniform(-1,1,N); b=lp(np.tile(b,3),900+bright*4200,r)[N:2*N]; b-=b.mean(); y=np.zeros(n); buf=np.concatenate([b,[0,0]]); buf=list(b); i=0; prev=0.
    for k in range(n):
        v=buf[i]; w=buf[(i+1)%N]; y[k]=v; buf[i]=.996*((1-.5*(1-bright*.55))*v+.5*(1-bright*.55)*w); i=(i+1)%N
    return y,CLK and r/N
def resamp(y,m,r):
    N=int(r/f0(m)); k=(r/f0(m))/N; i=np.arange(int(len(y)*1))/k; return np.interp(i,np.arange(len(y)),y)
def pad(q):
    """warm reeds and strings, its last stretch a seamless loop"""
    A=int(RC*.55)//2*2; L=int(RC*.72)//2*2; n=A+L; t=np.arange(n)/RC; w=np.arange(n)-A; dur=L/RC; x=np.zeros(n)
    for m in CH[q]:
        for det in (-.45,.45):
            c=max(1,round(f0(m)*dur+det)); ph=rng.random()*T
            for z in range(1,12):
                if c*z/dur<RC*.42: x+=np.sin(T*c*z*w/L+ph*z)/z*(1 if z%2 else .5)/(1+(c*z/dur/1300)**2)
    return x*np.clip(t/.14,0,1)**1.2,(A,L)
for q in 'mM': x,l=pad(q); add('ch'+q,x,loop=l)
def koto(m,r,s,seed): y,_=string(m,s,r,.95,seed); y=resamp(y,m,r); t=np.arange(len(y))/r; b=1+.0; return (y+.25*np.sin(T*f0(m)*t)*np.exp(-t*5))*np.exp(-t*2.6)*np.minimum(1,t*3000)
add('koto',koto(69,CLK/226,.62,5)); add('kotoh',koto(81,CLK/202,.42,8))
def flute():
    """a bamboo flute: breath first, then a loop"""
    P=32; A=P*60; L=P*48; n=A+L; i=np.arange(n); w=i/P; r=f0(69)*P; t=i/r; e=np.clip(t/.07,0,1)**.8; sw=np.sin(T*(i-A)/L); x=np.sin(T*w)*(1+.10*sw)+.42*np.sin(2*T*w+.5)+.16*np.sin(3*T*w)*(1-.2*sw)+.07*np.sin(4*T*w+1)
    b=norm(bp(rng.normal(size=n),700,3200,r)); return x*e+b*(.45*np.exp(-t*26)+.05*np.clip((A-i)/A,0,1)),(A,L)
x,l=flute(); add('flute',x,loop=l,gain=.8,kick=2)
def turn(): n=int(RC*.8); t=np.arange(n)/n; x=rng.normal(size=n); g=np.abs(lp(rng.normal(size=n),60,RC)); y=sum(bp(x,f,f*1.8,RC)*np.exp(-(t*3-k)**2*2) for k,f in enumerate((500,1100,2000,3000))); return y*(.35+g/g.max())*np.sin(np.pi*t)**.8
add('turn',turn(),gain=.8)
# ---------------------------------------------------------------- score
BARS=63; NAMES={n:i+1 for i,n in enumerate(ORDER)}; cells=[[[0,255,0] for _ in range(4)] for _ in range(BARS*16+48)]
ROOT={'bass':(38,428),'koto':(69,226),'kotoh':(81,202),'chm':(50,428),'chM':(50,428)}
FIX={'fold':320,'step':320,'run':320,'fill':320,'boom':320,'turn':428}; WAVE={'flute':32}
def play(c,row,ins,vol,m=None):
    if ins=='koto' and m>=77: ins='kotoh'
    if ins in FIX: p=FIX[ins]
    elif ins in WAVE: p=round(CLK/(WAVE[ins]*f0(m)))
    else: r,q=ROOT[ins]; p=round(q*2**((r-m)/12))
    assert 124<=p<=1100,(ins,m,p); cells[row][c]=[NAMES[ins],min(vol,64),p]
def setv(c,row,v):
    if cells[row][c][0]==0: cells[row][c][1]=v

Dm,F_,C_,G_,Am,Bb=(38,'m',50),(41,'M',41),(36,'M',48),(43,'M',43),(45,'m',45),(34,'M',46)
TONES={'m':[0,7,10,12,15,19,22,24],'M':[0,7,12,14,19,24,26,31]}
TUNE={'O':[(Dm,[(0,69),(6,74),(12,72)]),(Dm,[(0,69),(6,67),(8,65),(12,67)]),(F_,[(0,69),(6,72),(12,74)])],
 'A':[(Dm,[(0,74),(3,77),(6,79),(8,81),(14,79)]),(C_,[(0,79),(4,76),(6,74),(8,72),(12,74)]),(F_,[(0,77),(3,79),(6,81),(8,84),(14,81)]),(G_,[(0,79),(4,81),(8,74)])],
 'B':[(Dm,[(0,81),(4,84),(6,86),(12,84)]),(F_,[(0,84),(4,81),(8,79),(12,77)]),(C_,[(0,79),(3,76),(6,79),(8,84),(12,79)]),(G_,[(0,79),(6,83),(8,86),(12,81)])],
 'S':[(Dm,[(0,69),(8,74)]),(C_,[(0,76),(6,74),(10,72)]),(F_,[(0,77),(8,81)]),(G_,[(0,79),(6,81),(12,74)]),(Dm,[(0,81),(8,77),(12,79)])],
 'M':[(G_,[(0,74),(2,79),(4,81),(8,79),(10,74),(12,76)]),(Dm,[(0,77),(2,74),(4,72),(8,74)]),(C_,[(0,76),(2,79),(4,84),(8,79),(12,76)]),(Dm,[(0,74),(8,69)])],
 'Z':[(Dm,[(0,74),(8,69)])]}
s=lambda n,*k:[TUNE[n][i] for i in (k or range(len(TUNE[n])))]
PLAN=s('O') +s('A')+s('A') +s('B')+s('A')+s('B') +s('S')+s('S') +s('M')+s('M',0) +s('A')+s('B',0,1,2) +s('O') +s('B')+s('A',0,1) +s('S')+s('A',0,1,2)+s('Z'); assert len(PLAN)==BARS,len(PLAN)
KICKROWS=set()
def drums(b,k,v=52):
    for h,g in enumerate(k.split()):
        if g=='-': continue
        r=b*16+h*8; play(0,r,g,min(60,v*11//10))
        for i in KICKS[g]: KICKROWS.add(r+i)
def walk(b,style,v=54):
    (root,q,_)=PLAN[b][0]; r=b*16; th={'m':3,'M':4}[q]; f=lambda m:m+12*(m<31)-12*(m>45)
    L={0:[(0,root)],1:[(0,root),(8,root+7)],2:[(0,root),(6,root+12*(root<34)),(8,root+7),(12,root+7),(14,root+7)]}[style]
    for i,m in L: play(1,r+i,'bass',v if i%8==0 else v*4//5,f(m))
def pad(b,v): _,q,m=PLAN[b][0]; play(2,b*16,'ch'+q,v,m)
def arp(b,c,v,rows=(0,2,4,6,8,10,12,14),ins='koto',up=12,pat=(0,1,2,3,4,3,2,1)):       # broken chords on the harp
    root,q=PLAN[b][0][2],PLAN[b][0][1]
    for n,i in enumerate(rows):
        m=root+TONES[q][pat[n%len(pat)]]+up; play(c,b*16+i,ins,v if i%8==0 else v*3//4 if i%4==0 else v*3//5,m)
def tune(b,ins,v,up=0,echo=1):
    r=b*16; t=PLAN[b][1]; v=min(60,v*6//5); up-=12*(ins=='flute')
    for n,(i,m) in enumerate(t):
        end=t[n+1][0] if n+1<len(t) else 16; play(3,r+i,ins,v if i%8==0 else v*7//8,m+up)
        if ins!='flute' and echo and end-i>=4: play(3,r+i+3,ins,v//3,m+up)
        if ins!='flute' and echo and end-i>=8: play(3,r+i+6,ins,v//6,m+up)
        if ins=='flute':
            for z in range(3,end-i): setv(3,r+i+z,max(v-(z-2)*v//14,v//4))
            if end-i>=3: setv(3,r+end-1,v//5)

SCENES=[3,11,23,33,38,45]                            # a page turns where a new scene starts
for b in range(BARS):
    r=b*16
    if b<3: tune(b,'koto',50); b and arp(b,2,24,(8,10,12,14)); drums(b,'fold fold',38) if b else None
    elif b<11:
        k=b-3; arp(b,2,34+k); walk(b,0 if k<4 else 1,50); tune(b,'koto',54) if k<4 else tune(b,'flute',44); drums(b,'fold fold' if k<2 else 'step fold' if k<7 else 'step fill',44)
    elif b<23:
        k=b-11; drums(b,'run fill' if k%4==3 else 'run run',54); walk(b,2,56); arp(b,2,42) if k%8<4 else pad(b,38); tune(b,'flute',50) if k<4 or k>=8 else tune(b,'koto',58)
    elif b<33:                                       # the sea: hardly any drums until the whale jumps in the seventh bar
        k=b-23; pad(b,36); tune(b,'flute',46) if k!=6 else tune(b,'koto',46); walk(b,0,48); k in (3,7) and drums(b,'boom -',60); k==6 and drums(b,'- fill',50); k>7 and drums(b,'fold fold',40)
    elif b<38: k=b-33; drums(b,'step step',46); arp(b,2,40,tuple(range(16)) if k%2 else (0,2,3,4,6,8,10,11,12,14)); walk(b,1,52); tune(b,'koto',54)
    elif b<45: k=b-38; drums(b,'run run' if k!=6 else 'run fill',54); walk(b,2,56); arp(b,2,42,tuple(range(16)) if k>3 else (0,2,4,6,8,10,12,14)); tune(b,'flute' if k<4 else 'koto',50)
    elif b<48: k=b-45; arp(b,2,40-6*k); tune(b,'koto',46-5*k); k<2 and walk(b,0,40); k==2 and drums(b,'- fill',46)
    elif b<54: k=b-48; k==0 and drums(b,'boom step',64); k and drums(b,'run run' if k!=5 else 'run fill',52); walk(b,0 if k<1 else 2,58); pad(b,42); tune(b,'flute',54)
    else:
        k=b-54; tune(b,'koto',50 if k<6 else 40-7*(k-6)); pad(b,20 if k<6 else 17-4*(k-6)); k<7 and walk(b,0,32); k<5 and drums(b,'fold fold',46)
for b in SCENES: play(0,b*16-4,'turn',50)
for b in range(1,BARS):
    if cells[b*16][3][0]==0: cells[b*16][3][1]=0
for c in range(4): setv(c,BARS*16,0)
def sounding():
    bad=[]; now={1:None,2:None,3:None}; IDX={v:k for k,v in NAMES.items()}
    for r in range(BARS*16):
        for c in (1,2,3):
            i,v,p=cells[r][c]
            if i:
                n=IDX[i]; q=None
                if n in ROOT: m=ROOT[n][0]-12*np.log2(p/ROOT[n][1]); q=[round(m+x-50) for x in CH[n[-1]]] if n[:2]=='ch' else [round(m)]
                elif n in WAVE: q=[round(69+12*np.log2(CLK/WAVE[n]/p/440))]
                now[c]=q
            if v==0: now[c]=None
        if cells[r][3][0] and now[3]:
            for c in (1,2):
                for x in now[c] or []:
                    if (now[3][0]-x)%12 in (1,11): bad.append((r//16,r%16,now[3][0],x))
    return bad
print('semitones against bass or chord:',sounding())
for r in KICKROWS: cells[r][0].append(1)
first=['koto','kotoh','fold','bass','turn']; ORDER=first+[n for n in ORDER if n not in first]
pcm=bytearray(4); INS=[None]*len(NAMES); split=0
for n in ORDER:
    d,l,k=SND[n]; off=len(pcm); pcm+=d; INS[NAMES[n]-1]=(off,off+l[0] if l else 0,len(d)//2,l[1]//2 if l else 2,k)
    if n==first[-1]: split=len(pcm)
(H/'data/snd0.bin').write_bytes(bytes(pcm[:split])); (H/'data/snd1.bin').write_bytes(bytes(pcm[split:]))
(H/'src/song.h').write_text('// generated by song/song.py. A volume of 128 more: there is a kick in the groove here\ntypedef struct{u32 off,loop;u16 len,looplen;u8 kick,pad;}Ins;typedef struct{u8 ins,vol;u16 per;}Cell;\n#define PCM %d\nstatic const Ins ins[]={'%len(pcm)+','.join('{%d,%d,%d,%d,%d,0}'%i for i in INS)+'};\nstatic const Cell song[]={'+','.join('{%d,%d,%d}'%(c[0],(c[1]|128 if c[1]!=255 else 254) if len(c)>3 else c[1],c[2]) for r in cells for c in r)+'};\n')
print('snd0',split,'snd1',len(pcm)-split,{n:len(SND[n][0]) for n in ORDER})
