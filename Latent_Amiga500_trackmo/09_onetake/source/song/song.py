"""ONE TAKE soundtrack, "Carry the Light": 69 bars, 125 BPM, straight sixteenths of 6 fields, A minor.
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
def kick(): t,n=tt(.26); f=50+80*np.exp(-t*34)+180*np.exp(-t*190); return np.tanh(1.5*np.sin(T*np.cumsum(f)/RD)*np.exp(-t*11))
def brush(s=.17): t,n=tt(s); return norm(bp(rng.normal(size=n),900,4600,RD))*np.minimum(1,t/.006)*np.exp(-t*19)
def snare(): t,n=tt(.2); return norm(hp(rng.normal(size=n),1300,RD))*np.exp(-t*24)*.8+.5*np.sin(T*(190*t+4*(1-np.exp(-45*t))))*np.exp(-t*28)
def snap(): t,n=tt(.12); return norm(bp(rng.normal(size=n),1500,3300,RD))*(np.exp(-t*70)+.5*np.exp(-np.abs(t-.016)*260))
def ride(): t,n=tt(.24); return (norm(hp(rng.normal(size=n),4600,RD,4))*.6+sum(np.sin(T*f*t+f) for f in (3170,4130,4790,5230))*.16)*np.exp(-t*13)
def tick(): t,n=tt(.05); return norm(hp(rng.normal(size=n),4200,RD,4))*np.exp(-t*80)
def tom(m): t,n=tt(.28); f=f0(m)*(1+.25*np.exp(-t*30)); return np.sin(T*np.cumsum(f)/RD)*np.exp(-t*12)
def stepr(p): t,n=tt(.13); x=norm(bp(rng.normal(size=n),500*p,2300*p,RD)); return x*np.exp(-t*85)+.8*np.sin(T*210*p*t)*np.exp(-t*60)+.5*np.roll(x*np.exp(-t*60),int(.028*RD))
KIT={'K':(kick,.8),'S':(snare,.6),'b':(brush,.45),'n':(snap,.7),'r':(ride,.42),'t':(tick,.30),'L':(lambda:tom(43),.6),'M':(lambda:tom(48),.55),'H':(lambda:tom(53),.5)}
KICKS={}
def groove(name,rows,gain=1):
    x=np.zeros(HALF+4000)
    for i,cell in enumerate(rows):
        for c in cell:
            if c=='.': continue
            y,v=KIT[c][0](),KIT[c][1]; a=int(RD*ROWT[i]/49.92); y=y[:len(x)-a]; x[a:a+len(y)]+=y*v*(1 if i%2==0 else .85)
    x=np.tanh(x[:HALF-40]*1.1); add(name,x,gain=gain); KICKS[name]=[i for i,c in enumerate(rows) if 'K' in c]
groove('soft',['K','.','t','.','b','.','t','t'],.8)
groove('beat',['Kr','t','r','t','rbS','t','Kr','bt'])
groove('fill',['Kr','t','M','t','SH','M','SL','SL'])
# ---------------------------------------------------------------- tonal
RC=CLK/428; RB=CLK/320
def bass():
    """a plucked double bass"""
    n=int(RC*.55); t=np.arange(n)/RC; f=f0(38)*(1+.012*np.exp(-t*30)); p=T*np.cumsum(f)/RC; x=np.sin(p)*np.exp(-t*2.2)+.7*np.sin(2*p+.3)*np.exp(-t*4.5)+.4*np.sin(3*p)*np.exp(-t*8)+.25*np.sin(4*p)*np.exp(-t*12)
    return np.tanh(1.6*(x+.25*norm(bp(rng.normal(size=n),300,1500,RC))*np.exp(-t*90)))*np.minimum(1,t*400)
add('bass',bass())
CH={'m':[50,57,60,65],'M':[50,57,64,66],'7':[50,60,66,69]}       # on D: minor seventh; major with the ninth; dominant seventh. No semitones inside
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
def pluck(m,r,s,seed): y,_=string(m,s,r,.72,seed); y=resamp(y,m,r); t=np.arange(len(y))/r; return y*np.exp(-t*3.2)
def double(m,r,s): a=pluck(m,r,s,5); b=pluck(m,r,s,8); d=int(.006*r); a=a.copy(); a[d:]+=.7*b[:-d]; return a
add('harp',double(69,CLK/226,.5)); add('harph',double(81,CLK/202,.34))
def cel(m,r,s): n=int(r*s); t=np.arange(n)/r; f=f0(m); return (np.sin(T*f*t)*np.exp(-t*3.4)+.5*np.sin(T*2.01*f*t)*np.exp(-t*6)+.3*np.sin(T*4.02*f*t)*np.exp(-t*12)*(4*f<r*.45))*np.minimum(1,t*900)
add('cel',cel(81,CLK/202,.56))
def bow():
    """a bowed string: slow attack, then a loop"""
    P=32; A=P*70; L=P*48; n=A+L; i=np.arange(n); w=i/P; r=f0(69)*P; t=i/r; e=np.clip(t/.11,0,1)**.9; sw=np.sin(T*(i-A)/L)
    x=sum(np.sin(T*k*w+k*k*.4)/k**1.15*(1+.18*sw*(-1)**k)*(1.5 if k in (2,3,5) else 1) for k in range(1,11)); return x*e+.03*rng.normal(size=n)*np.clip((A-i)/A,0,1),(A,L)
x,l=bow(); add('bow',x,loop=l,gain=.8,kick=2)
def breath():
    n=int(RC*1.15); t=np.arange(n)/n; x=rng.normal(size=n); y=bp(x,380,1500,RC)+.5*bp(x,1500,3300,RC); return y*np.clip(t/.09,0,1)*np.exp(-np.maximum(t-.35,0)*5)
add('blow',breath(),gain=.95)
def rise(): n=int(RC*1.05); t=np.arange(n)/n; x=rng.normal(size=n); y=sum(bp(x,f,f*1.7,RC)*np.exp(-(t*3-k)**2*2.2) for k,f in enumerate((300,700,1500,2300))); return y*t**1.5*np.minimum(1,(1-t)*30)
add('rise',rise(),gain=.65)
# ---------------------------------------------------------------- score
BARS=69; NAMES={n:i+1 for i,n in enumerate(ORDER)}; cells=[[[0,255,0] for _ in range(4)] for _ in range(BARS*16+16)]
ROOT={'bass':(38,428),'harp':(69,226),'harph':(81,202),'cel':(81,202),'chm':(50,428),'chM':(50,428)}
FIX={'soft':320,'beat':320,'fill':320,'rise':428,'blow':428}; WAVE={'bow':32}
def play(c,row,ins,vol,m=None):
    if ins=='harp' and m>=77: ins='harph'
    if ins in FIX: p=FIX[ins]
    elif ins in WAVE: p=round(CLK/(WAVE[ins]*f0(m)))
    else: r,q=ROOT[ins]; p=round(q*2**((r-m)/12))
    assert 124<=p<=1100,(ins,m,p); cells[row][c]=[NAMES[ins],min(vol,64),p]
def setv(c,row,v):
    if cells[row][c][0]==0: cells[row][c][1]=v
Am,F_,C_,G_,Dm,Em=(33,'m',45),(41,'M',41),(36,'M',48),(31,'M',43),(38,'m',50),(40,'m',52)
TONES={'m':[0,7,10,15,19,22],'M':[0,7,14,16,19,26]}
TUNE={'A':[(Am,[(0,76),(4,81),(6,79),(8,76),(12,72)]),(F_,[(0,77),(4,81),(8,79),(12,72)]),(C_,[(0,76),(4,79),(8,84),(12,79)]),(G_,[(0,74),(4,79),(6,81),(8,83),(12,74)])],
 'A2':[(Am,[(0,81),(6,79),(8,76),(12,74)]),(F_,[(0,72),(4,77),(8,81)]),(Dm,[(0,77),(4,74),(8,81),(12,79)]),(Em,[(0,79),(4,76),(8,71),(12,74)])],
 'B':[(Dm,[(0,77),(3,81),(6,84),(12,81)]),(G_,[(0,83),(6,79),(8,74)]),(C_,[(0,76),(3,79),(6,84),(12,79)]),(Am,[(0,81),(8,76)]),
      (Dm,[(0,74),(4,77),(8,81)]),(F_,[(0,84),(6,81),(8,77)]),(G_,[(0,79),(6,83),(8,86),(12,83)]),(Em,[(0,83),(8,79)])],
 'Z':[(Am,[(0,81),(8,76)])]}
s=lambda n,*k:[TUNE[n][i] for i in (k or range(len(TUNE[n])))]
PLAN=s('Z')+s('Z')+s('A')+s('A2')+s('B') +s('A')+s('A2')+s('Z')+s('A2',3) +s('A')+s('A2')+s('A')+s('A2',3) +s('B')+s('A2')+s('A',0,1) +s('A')+s('A2')+s('A')+s('Z')+s('Z'); assert len(PLAN)==BARS,len(PLAN)
KICKROWS=set()
def drums(b,k,v=52):
    for h,g in enumerate(k.split()):
        if g=='-': continue
        r=b*16+h*8; play(0,r,g,min(64,v*6//5))
        for i in KICKS[g]: KICKROWS.add(r+i)
def walk(b,style,v=54):
    (root,q,_)=PLAN[b][0]; r=b*16; th={'m':3,'M':4}[q]; f=lambda m:m+12*(m<31)-12*(m>45)
    L={0:[(0,root)],1:[(0,root),(8,root+7)],2:[(0,root),(6,root+12),(8,root+7),(12,root+th),(14,root+7)]}[style]
    for i,m in L: play(1,r+i,'bass',v if i%8==0 else v*4//5,f(m))
def pad(b,v): _,q,m=PLAN[b][0]; play(2,b*16,'ch'+q,v,m)
def arp(b,c,v,rows=(0,2,4,6,8,10,12,14),ins='harp',up=12,pat=(0,1,2,3,4,3,2,1)):       # broken chords on the harp
    root,q=PLAN[b][0][2],PLAN[b][0][1]
    for n,i in enumerate(rows):
        m=root+TONES[q][pat[n%len(pat)]]+up; play(c,b*16+i,ins,v if i%8==0 else v*3//4 if i%4==0 else v*3//5,m)
def tune(b,ins,v,up=0,echo=1):
    r=b*16; t=PLAN[b][1]; v=min(64,v*5//4); up-=12*(ins=='bow')
    for n,(i,m) in enumerate(t):
        end=t[n+1][0] if n+1<len(t) else 16; play(3,r+i,ins,v if i%8==0 else v*7//8,m+up)
        if ins!='bow' and echo and end-i>=4: play(3,r+i+3,ins,v//3,m+up)
        if ins!='bow' and echo and end-i>=8: play(3,r+i+6,ins,v//6,m+up)
        if ins=='bow':
            for z in range(3,end-i): setv(3,r+i+z,max(v-(z-2)*v//14,v//4))
            if end-i>=3: setv(3,r+end-1,v//5)
for b in range(BARS):
    r=b*16
    if b<2: pad(b,20+b*8); tune(b,'cel',34) if b else None; b==0 and play(0,r+8,'rise',44)
    elif b<6: pad(b,34); tune(b,'cel',44); walk(b,0,44)
    elif b<10: pad(b,34); tune(b,'harp',52); walk(b,1,50); drums(b,'soft soft' if b<9 else 'soft fill',40)
    elif b<16: drums(b,'beat soft' if b%2 else 'soft beat',46); arp(b,2,40); walk(b,1); tune(b,'bow',44)
    elif b==16:                                      # it breathes in, and blows the lamp out in the middle of the bar
        arp(b,2,30,(0,2,4,6)); play(3,r,'bow',30,67); play(0,r+8,'blow',64); [setv(3,r+i,v) for i,v in ((4,20),(7,0))]; setv(2,r+8,0)
    elif b==17: play(1,r,'bass',20,40); tune(b,'cel',22) ; pad(b,14)
    elif b<22: pad(b,30); tune(b,'cel',42); play(1,r,'bass',50,PLAN[b][0][0]); play(1,r+8,'bass',42,PLAN[b][0][0]+(12 if PLAN[b][0][0]<34 else 0))
    elif b<26: pad(b,34); tune(b,'bow',38); play(1,r,'bass',54,PLAN[b][0][0]); play(1,r+8,'bass',46,PLAN[b][0][0]+(12 if PLAN[b][0][0]<34 else 0)); drums(b,'soft soft',34)
    elif b<28: arp(b,2,36+8*(b-26),tuple(range(0,16,2)) if b<27 else tuple(range(16)),up=12); tune(b,'cel',30); b==27 and play(0,r,'rise',54); walk(b,0,40)
    elif b<41:
        k=b-28; drums(b,('beat beat' if k%4!=3 else 'beat fill') if k<12 else 'soft -',54); walk(b,2 if k<12 else 0,56); (arp(b,2,42) if k<4 or k>=8 else pad(b,40)); tune(b,'harp' if k<4 else 'bow' if k<8 else 'cel',54 if k<4 else 46 if k<8 else 50)
        if k==12: setv(0,r+8,0)
    elif b<55:
        k=b-41; pad(b,36) if k<8 else arp(b,2,40); walk(b,0 if k<2 else 1,50); tune(b,'bow' if k<8 else 'harp',44 if k<8 else 52)
        if k>1: drums(b,'soft soft' if k<8 else 'beat soft' if k<13 else 'soft -',40)
    else:
        k=b-55; tune(b,'cel' if k<4 or k>=8 else 'harp',(44 if k<8 else 36) if k<12 else 26-10*(k-12)); (arp(b,2,34) if k<8 else pad(b,30 if k<12 else 20-8*(k-12)))
        if 1<k<12: walk(b,0 if k<4 or k>7 else 1,44)
        if 3<k<9: drums(b,'soft soft' if k<8 else 'soft -',34)
        if k==13: [setv(3,r+i,max(10-i,0)) for i in range(9,16)]; [setv(2,r+i,max(12-i,0)) for i in range(1,16)]
for b in range(1,BARS):                              # a voice that rests in this bar is let go
    if cells[b*16][3][0]==0 and b!=17: cells[b*16][3][1]=0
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
first=['chm','cel','bass','harph','chM','rise']; ORDER=first+[n for n in ORDER if n not in first]
pcm=bytearray(4); INS=[None]*len(NAMES); split=0
for n in ORDER:
    d,l,k=SND[n]; off=len(pcm); pcm+=d; INS[NAMES[n]-1]=(off,off+l[0] if l else 0,len(d)//2,l[1]//2 if l else 2,k)
    if n==first[-1]: split=len(pcm)
(H/'data/snd0.bin').write_bytes(bytes(pcm[:split])); (H/'data/snd1.bin').write_bytes(bytes(pcm[split:]))
(H/'src/song.h').write_text('// generated by song/song.py. A volume of 128 more: there is a kick in the groove here\ntypedef struct{u32 off,loop;u16 len,looplen;u8 kick,pad;}Ins;typedef struct{u8 ins,vol;u16 per;}Cell;\n#define PCM %d\nstatic const Ins ins[]={'%len(pcm)+','.join('{%d,%d,%d,%d,%d,0}'%i for i in INS)+'};\nstatic const Cell song[]={'+','.join('{%d,%d,%d}'%(c[0],(c[1]|128 if c[1]!=255 else 254) if len(c)>3 else c[1],c[2]) for r in cells for c in r)+'};\n')
print('snd0',split,'snd1',len(pcm)-split,{n:len(SND[n][0]) for n in ORDER})
