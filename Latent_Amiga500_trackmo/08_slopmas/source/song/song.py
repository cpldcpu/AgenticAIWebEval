"""MERRY SLOPMAS soundtrack, "Please Hold for Christmas": 90 bars, 125 BPM, swung sixteenths of 7 and 5 fields, G major.
Quotes: Jingle Bells (J. Pierpont, 1857), Deck the Halls (Welsh, printed 1794), Silent Night (F. X. Gruber, 1818).
Everything is synthesised here; -> data/snd0.bin (before the start), data/snd1.bin, src/song.h"""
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
RD=CLK/320; HALF=int(RD*48/49.92); ROWT=[0,7,12,19,24,31,36,43]
def tt(s): n=int(RD*s); return np.arange(n)/RD,n
def kick(): t,n=tt(.26); f=50+80*np.exp(-t*34)+180*np.exp(-t*190); return np.tanh(1.5*np.sin(T*np.cumsum(f)/RD)*np.exp(-t*11))
def brush(s=.17): t,n=tt(s); return norm(bp(rng.normal(size=n),900,4600,RD))*np.minimum(1,t/.006)*np.exp(-t*19)
def snare(): t,n=tt(.2); return norm(hp(rng.normal(size=n),1300,RD))*np.exp(-t*24)*.8+.5*np.sin(T*(190*t+4*(1-np.exp(-45*t))))*np.exp(-t*28)
def snap(): t,n=tt(.12); return norm(bp(rng.normal(size=n),1500,3300,RD))*(np.exp(-t*70)+.5*np.exp(-np.abs(t-.016)*260))
def ride(): t,n=tt(.24); return (norm(hp(rng.normal(size=n),4600,RD,4))*.6+sum(np.sin(T*f*t+f) for f in (3170,4130,4790,5230))*.16)*np.exp(-t*13)
def tick(): t,n=tt(.05); return norm(hp(rng.normal(size=n),4200,RD,4))*np.exp(-t*80)
def tom(m): t,n=tt(.28); f=f0(m)*(1+.25*np.exp(-t*30)); return np.sin(T*np.cumsum(f)/RD)*np.exp(-t*12)
def stepr(p): t,n=tt(.13); x=norm(bp(rng.normal(size=n),500*p,2300*p,RD)); return x*np.exp(-t*85)+.8*np.sin(T*210*p*t)*np.exp(-t*60)+.5*np.roll(x*np.exp(-t*60),int(.028*RD))
def sleigh():
    t,n=tt(.2); x=sum(np.sin(T*f*t+f)*np.exp(-t*(16+k*3)) for k,f in enumerate((2870,3310,3890,4270,4730,5090)))
    return norm(x*(.55+.45*np.abs(np.sin(T*17*t)))+1.6*norm(hp(rng.normal(size=n),3600,RD,4))*np.exp(-t*20))
KIT={'K':(kick,.8),'S':(snare,.6),'b':(brush,.45),'n':(snap,.7),'r':(ride,.42),'t':(tick,.30),'L':(lambda:tom(43),.6),'M':(lambda:tom(48),.55),'H':(lambda:tom(53),.5),'j':(sleigh,.55),'i':(lambda:sleigh()*.5,.5)}
KICKS={}
def groove(name,rows,gain=1):
    x=np.zeros(HALF+4000)
    for i,cell in enumerate(rows):
        for c in cell:
            if c=='.': continue
            y,v=KIT[c][0](),KIT[c][1]; a=int(RD*ROWT[i]/49.92); y=y[:len(x)-a]; x[a:a+len(y)]+=y*v*(1 if i%2==0 else .8)
    x=np.tanh(x[:HALF-40]*1.1); add(name,x,gain=gain); KICKS[name]=[i for i,c in enumerate(rows) if 'K' in c]
groove('jing',['j','.','i','.','j','.','i','i'],.6)
groove('soft',['Kj','.','i','t','rj','.','i','.'],.8)
groove('a',['Krj','t','i','t','Srj','.','iK','r'])
groove('b',['Krj','t','iK','t','Srj','t','i','bt'])
groove('four',['Krj','i','rj','i','KSj','i','rj','it'])
groove('fill',['Krj','L','SM','M','SH','H','SjM','SL'])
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
def strum(q):
    n=int(RC*.36); x=np.zeros(n)
    for k,m in enumerate(CH[q]):
        d=int(k*.009*RC); y,_=string(m+12,.36,RC*1.0,.55,seed=k+3); y=resamp(y,m+12,RC); x[d:]+=y[:n-d]*[1,.8,.8,.9][k]
    t=np.arange(n)/RC; return x*np.exp(-np.maximum(t-.10,0)*13)
def resamp(y,m,r):
    N=int(r/f0(m)); k=(r/f0(m))/N; i=np.arange(int(len(y)*1))/k; return np.interp(i,np.arange(len(y)),y)
for q in 'mM7': add('st'+q,strum(q))
def pad(q):
    """warm reeds and strings, its last stretch a seamless loop"""
    A=int(RC*.55)//2*2; L=int(RC*.72)//2*2; n=A+L; t=np.arange(n)/RC; w=np.arange(n)-A; dur=L/RC; x=np.zeros(n)
    for m in CH[q]:
        for det in (-.45,.45):
            c=max(1,round(f0(m)*dur+det)); ph=rng.random()*T
            for z in range(1,12):
                if c*z/dur<RC*.42: x+=np.sin(T*c*z*w/L+ph*z)/z*(1 if z%2 else .5)/(1+(c*z/dur/1300)**2)
    return x*np.clip(t/.14,0,1)**1.2,(A,L)
for q in 'mM7': x,l=pad(q); add('ch'+q,x,loop=l)
def pluck(m,r,s,seed): y,_=string(m,s,r,.72,seed); y=resamp(y,m,r); t=np.arange(len(y))/r; return y*np.exp(-t*3.2)
def double(m,r,s): a=pluck(m,r,s,5); b=pluck(m,r,s,8); d=int(.006*r); a=a.copy(); a[d:]+=.7*b[:-d]; return a
add('man',double(74,CLK/226,.42)); add('manh',double(82,CLK/202,.34))
def vib(m,r,s): n=int(r*s); t=np.arange(n)/r; f=f0(m); return (np.sin(T*f*t)*np.exp(-t*2.6)*(1+.22*np.sin(T*5.6*t))+.32*np.sin(T*4*f*t)*np.exp(-t*11)*(4*f<r*.45))*np.minimum(1,t*700)
add('vib',vib(74,CLK/254,.75))
def clar():
    P=28; A=P*60; L=P*44; n=A+L; i=np.arange(n); w=i/P; r=f0(72)*P; t=i/r; e=np.clip(t/.05,0,1)**.8; sw=.5+.5*np.sin(T*(i-A)/L)
    x=np.sin(T*w)+(.42+.08*sw)*np.sin(3*T*w+.2)+(.17+.06*sw)*np.sin(5*T*w+.4)+.07*np.sin(2*T*w)+.06*np.sin(7*T*w); return x*e*(1+.12*np.exp(-t*12))+.02*rng.normal(size=n)*np.clip((A-i)/A,0,1),(A,L)
x,l=clar(); add('cla',x,loop=l,gain=.8,kick=2)
def organ():
    P=26; A=P*40; L=P*30; n=A+L; w=np.arange(n)/P; t=np.arange(n)/(f0(72)*P); q=np.sin(T*(np.arange(n)-A)/L*2); x=np.sin(T*w)+.55*np.sin(2*T*w+.5+.25*q)+.18*np.sin(4*T*w)+.12*np.sin(3*T*w); return x*np.clip(t/.012,0,1),(A,L)
x,l=organ(); add('org',x,loop=l,gain=.72,kick=0)
def swell():
    n=int(RC*1.7); t=np.arange(n)/n; x=rng.normal(size=n); y=sum(bp(x,f,f*1.7,RC)*np.exp(-(t*3-k)**2*2.2) for k,f in enumerate((300,700,1500,2300))); return y*t**1.5*np.minimum(1,(1-t)*30)
add('rise',swell(),gain=.7)
def ding(): r=CLK/214; n=int(r*.45); t=np.arange(n)/r; return sum(np.sin(T*f*t)*np.exp(-t*d)*g for f,d,g in ((1568,5,1),(3136,8,.5),(4710,12,.35),(6280,16,.2)))
add('ding',ding(),gain=.5)
# ---------------------------------------------------------------- score
BARS=90; NAMES={n:i+1 for i,n in enumerate(ORDER)}; cells=[[[0,255,0] for _ in range(4)] for _ in range(BARS*16+16)]
ROOT={'bass':(38,428),'man':(74,226),'manh':(82,202),'vib':(74,254),**{k+q:(50,428) for k in ('st','ch') for q in 'mM7'}}
FIX={'jing':320,'soft':320,'a':320,'b':320,'four':320,'fill':320,'rise':428,'ding':214}
WAVE={'cla':28,'org':26}
def play(c,row,ins,vol,m=None):
    if ins=='man' and m>=80: ins='manh'
    if ins in FIX: p=FIX[ins]
    elif ins in WAVE: p=round(CLK/(WAVE[ins]*f0(m)))
    else: r,q=ROOT[ins]; p=round(q*2**((r-m)/12))
    assert 124<=p<=1100,(ins,m,p); cells[row][c]=[NAMES[ins],min(vol,64),p]
def setv(c,row,v):
    if cells[row][c][0]==0: cells[row][c][1]=v
G,C,D,D7,Em,Am=(31,'M',43),(36,'M',48),(38,'M',50),(38,'7',50),(40,'m',52),(33,'m',45)
# The theme, written out: (row, note)
TUNE={'A1':[(G,[(0,74),(4,79),(6,81),(8,83),(12,81)]),(Em,[(0,79),(6,76),(8,79),(12,83)]),(C,[(0,79),(3,76),(6,79),(8,84),(12,79)]),(D7,[(0,81),(6,78),(8,74)])],
 'A2':[(G,[(0,83),(3,81),(6,79),(8,74)]),(C,[(0,76),(6,79),(8,84),(12,79)]),(D7,[(0,81),(3,78),(6,81),(10,84),(12,81)]),(G,[(0,79)])],
 'B1':[(Em,[(0,83),(6,79),(8,76)]),(C,[(0,79),(6,76),(8,72),(12,76)]),(Am,[(0,81),(6,84),(8,81),(12,76)]),(D7,[(0,78),(6,81),(8,84),(12,81)])],
 # Jingle Bells, the chorus
 'J1':[(G,[(0,71),(4,71),(8,71)]),(G,[(0,71),(4,71),(8,71)]),(G,[(0,71),(4,74),(8,67),(14,69)]),(G,[(0,71)])],
 'J2':[(C,[(0,72),(4,72),(8,72),(14,72)]),(G,[(0,72),(4,71),(8,71),(12,71),(14,71)]),(Am,[(0,71),(4,69),(8,69),(12,71)]),(D7,[(0,69),(8,74)])],
 'J3':[(C,[(0,72),(4,72),(8,72),(14,72)]),(G,[(0,72),(4,71),(8,71),(12,71),(14,71)]),(D7,[(0,74),(4,74),(8,72),(12,69)]),(G,[(0,67)])],
 # Deck the Halls
 'D':[(G,[(0,74),(6,72),(8,71),(12,69)]),(G,[(0,67),(4,69),(8,71),(12,67)]),(D,[(0,69),(2,71),(4,72),(6,69),(8,71),(14,69)]),(G,[(0,67),(4,66),(8,67)])],
 'DM':[(D7,[(0,69),(6,71),(8,72),(12,69)]),(G,[(0,71),(6,72),(8,74),(12,69)]),(Em,[(0,71),(2,73),(4,74),(8,76),(10,78),(12,79)]),(D7,[(0,78),(4,76),(8,74)])],
 # Silent Night, in four
 'S':[(G,[(0,74),(6,76),(8,74)]),(G,[(0,71)]),(G,[(0,74),(6,76),(8,74)]),(G,[(0,71)]),(D7,[(0,81),(8,81)]),(D7,[(0,78)]),(G,[(0,79),(8,79)]),(G,[(0,74)]),
      (D7,[(0,81),(6,81),(8,84),(12,81),(14,78)]),(G,[(0,79),(8,83)]),(G,[(0,79),(4,74),(8,71)]),(D7,[(0,74),(6,72),(8,69)]),(G,[(0,67)]),(G,[])],
 'I':[(G,[(0,74),(8,79)]),(C,[(0,76),(8,79)]),(Am,[(0,81),(8,76)]),(D7,[(0,78)])]}
s=lambda n,*k:[TUNE[n][i] for i in (k or range(len(TUNE[n])))]
PLAN=s('I')+s('A1')+s('A2')+s('J1')+s('J2')+s('A1')+s('A2')+s('D')+s('DM')+s('D',0,3)+s('B1')+s('A2')+s('A1')+s('A2')+s('B1')+s('B1')+s('A1')+s('A2')+s('J1')+s('J3',2,3)+s('S'); assert len(PLAN)==BARS,len(PLAN)
KICKROWS=set()
def drums(b,k,v=52):
    v=min(64,v*6//5)
    for h,g in enumerate(k.split()):
        if g=='-': continue
        r=b*16+h*8; play(0,r,g,v)
        for i in KICKS[g]: KICKROWS.add(r+i)
def walk(b,style,v=58):
    (root,q,_)=PLAN[b][0]; r=b*16; nx=PLAN[min(b+1,BARS-1)][0][0]; th={'m':3,'M':4,'7':4}[q]; f=lambda m:m+12*(m<31)-12*(m>45)
    if style==0: L=[(0,root),(8,root+7)]
    elif style==1: L=[(0,root),(4,root+th),(8,root+7),(12,nx+(2 if nx<root else -2) if abs(nx-root)>2 else root+7-12*(root>36))]
    else: L=[(0,root),(3,root+12),(4,root+7),(8,root),(10,root+th),(12,root+7),(14,root+12)]
    for i,m in L: play(1,r+i,'bass',v if i%8==0 else v*4//5,f(m))
def comp(b,kind,v):
    _,q,m=PLAN[b][0]; r=b*16
    if kind=='pad': play(2,r,'ch'+q,v,m)
    else:
        for i in {'two':(4,12),'gyp':(0,4,8,12),'syn':(0,3,6,10,12)}[kind]: play(2,r+i,'st'+q,v if i%8==4 or kind=='syn' else v*2//3,m)
def tune(b,ins,v,up=0,echo=1):
    v=min(64,v*5//4)
    r=b*16; t=PLAN[b][1]; up-=12*(ins=='cla')
    for n,(i,m) in enumerate(t):
        end=t[n+1][0] if n+1<len(t) else 16; play(3,r+i,ins,v if i%8==0 else v*7//8,m+up)
        if ins in ('man','vib') and echo and end-i>=5: play(3,r+i+3,ins,v//3,m+up)
        if ins=='man' and end-i>=6 and i+5<16: play(3,r+i+5,ins,v//4,m+up)
        if ins in WAVE:
            for z in range(2,end-i): setv(3,r+i+z,max(v-(z-1)*v//(12 if ins=='cla' else 9),v//4 if ins=='cla' else v//6))
            if end-i>=3: setv(3,r+end-1,v//6)
for b in range(BARS):
    r=b*16
    if b<4:                                         # the prompt
        comp(b,'pad',24+b*3); tune(b,'vib',42); b>=2 and drums(b,'jing jing',26+b*4)
    elif b<12: drums(b,('soft soft' if b<8 else 'a b') if b!=11 else 'a fill',46); comp(b,'two',44); walk(b,0 if b<8 else 1,54); tune(b,'man',52)
    elif b<20: drums(b,'four four' if b!=19 else 'a fill',50); comp(b,'two' if b%8!=5 else 'two',46); walk(b,1,56); tune(b,'org',46)
    elif b<28: drums(b,'soft soft' if b<27 else 'soft fill',46); comp(b,'gyp',42); walk(b,0,52); tune(b,'cla' if b<24 else 'man',46 if b<24 else 52)
    elif b<38: drums(b,'four four' if b not in (31,37) else 'four fill',56); comp(b,'syn',44); walk(b,2,56); tune(b,'man' if b<32 or b>35 else 'cla',56 if b<32 or b>35 else 46,12 if b<32 or b>35 else 0)
    elif b<46: comp(b,'pad',36); walk(b,0 if b<42 else 1,50); tune(b,'vib',52); drums(b,'jing jing' if b<42 else 'soft soft',44)
    elif b<54: drums(b,'soft soft' if b<53 else 'soft fill',44); comp(b,'two',44); walk(b,0,52); tune(b,'org' if b<50 else 'man',38 if b<50 else 52)
    elif b<62: drums(b,'a b' if b<61 else 'a fill',50); comp(b,'pad',34); walk(b,2 if b>=58 else 1,56); tune(b,'vib' if b<58 else 'cla',50 if b<58 else 46)
    elif b<70: drums(b,'four four' if b<69 else 'four fill',52); comp(b,'syn',44); walk(b,2,56); tune(b,'man' if b<66 else 'cla',54 if b<66 else 46)
    elif b<76: comp(b,'gyp',36); walk(b,0,46); tune(b,'vib',48,12); drums(b,'jing jing',32); 
    else:                                           # Silent Night
        k=b-76; comp(b,'pad',32 if k<12 else 26); tune(b,'vib' if k<8 else 'man',48 if k<8 else 44); k and k<12 and walk(b,0,40)
        if k in (0,4,8): play(0,r,'ding',26)
        if k==12: play(0,r+8,'ding',34); play(3,r+8,'vib',38,79)
        if k==13: play(3,r,'vib',26,71); play(3,r+8,'vib',20,67); [setv(2,r+i,max(22-i*2,0)) for i in range(1,16)]
def hush(b,c): cells[b*16][c][1]=0 if cells[b*16][c][0]==0 else cells[b*16][c][1]
for b in (76,): hush(b,1)
for b in (70,76,77): hush(b,0)
for b in range(BARS):                                   # a lead that loops stops where the next bar has another voice
    if cells[b*16][3][0]==0: cells[b*16][3][1]=0
# ---------------------------------------------------------------- checks: what sounds together
def sounding():
    bad=[]; now={1:None,2:None,3:None}; IDX={v:k for k,v in NAMES.items()}
    for r in range(BARS*16):
        for c in (1,2,3):
            i,v,p=cells[r][c]
            if i:
                n=IDX[i]; q=None
                if n in ROOT: m=ROOT[n][0]-12*np.log2(p/ROOT[n][1]); q=[round(m+x-50) for x in CH[n[-1]]] if n[:2] in ('ch','st') else [round(m)]
                elif n in WAVE: q=[round(69+12*np.log2(CLK/WAVE[n]/p/440))]
                now[c]=(q,r)
        if cells[r][3][0] and now[3] and now[3][0]:
            m=now[3][0][0]
            for c in (1,2):
                if now[c] and now[c][0]:
                    for x in now[c][0]:
                        if (m-x)%12 in (1,11): bad.append((r//16,r%16,m,x,'long' if cells[r][3][1]>30 and r%8==0 else 'short'))
    return bad
bad=sounding(); print('semitones against bass or chord:',len(bad),sorted({(b,rr,m,x) for b,rr,m,x,l in bad if l=='long'}))
for r in KICKROWS: cells[r][0].append(1)
first=['chM','ch7','chm','vib','jing']; ORDER=first+[n for n in ORDER if n not in first]
pcm=bytearray(4); INS=[None]*len(NAMES); split=0
for n in ORDER:
    d,l,k=SND[n]; off=len(pcm); pcm+=d; INS[NAMES[n]-1]=(off,off+l[0] if l else 0,len(d)//2,l[1]//2 if l else 2,k)
    if n==first[-1]: split=len(pcm)
(H/'data/snd0.bin').write_bytes(bytes(pcm[:split])); (H/'data/snd1.bin').write_bytes(bytes(pcm[split:]))
(H/'src/song.h').write_text('// generated by song/song.py. A volume of 128 more: there is a kick in the groove here\nstatic const Ins ins[]={'+','.join('{%d,%d,%d,%d,%d,0}'%i for i in INS)+'};\nstatic const Cell song[]={'+','.join('{%d,%d,%d}'%(c[0],(c[1]|128 if c[1]!=255 else 254) if len(c)>3 else c[1],c[2]) for r in cells for c in r)+'};\n')
print('snd0',split,'snd1',len(pcm)-split,{n:len(SND[n][0]) for n in ORDER})
