"""COLOURFAST soundtrack, "Hold and Modify": 103 bars, 107 BPM, swung sixteenths of 8 and 6 fields, A minor.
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
RD=CLK/320; HALF=int(RD*56/49.92); ROWT=[0,8,14,22,28,36,42,50]
def tt(s): n=int(RD*s); return np.arange(n)/RD,n
def kick():
    t,n=tt(.34); f=46+110*np.exp(-t*32)+260*np.exp(-t*190); return np.tanh(1.7*np.sin(T*np.cumsum(f)/RD)*np.exp(-t*8))
def snare():
    t,n=tt(.22); return norm(hp(rng.normal(size=n),1200,RD)*(np.exp(-t*24)+.35*np.exp(-t*9)))*.75+.5*np.sin(T*(178*t+5*(1-np.exp(-45*t))))*np.exp(-t*26)
def rim(): t,n=tt(.07); return (np.sin(T*1720*t)+.7*np.sin(T*1130*t+1))*np.exp(-t*75)*.7
def conga(m,slap=0,d=11):
    t,n=tt(.3); f=f0(m)*(1+.10*np.exp(-t*45)); x=np.sin(T*np.cumsum(f)/RD)*np.exp(-t*d)+.28*np.sin(T*np.cumsum(f*2.31)/RD)*np.exp(-t*30); return norm(x+slap*norm(bp(rng.normal(size=n),900,3600,RD))*np.exp(-t*70))
def shaker(s=.06): t,n=tt(s); return norm(hp(rng.normal(size=n),3800,RD,4))*np.minimum(1,t/.012)*np.exp(-np.maximum(t-.012,0)*55)
def hat(s=.16): t,n=tt(s); return norm(hp(rng.normal(size=n),4400,RD,4))*np.exp(-t*19)
def block(m): t,n=tt(.12); return np.sin(T*f0(m)*t)*np.exp(-t*38)+.3*np.sin(T*f0(m)*2.7*t)*np.exp(-t*60)
KIT={'K':(kick,.74),'S':(snare,.85),'r':(rim,.5),'L':(lambda:conga(50,.25),.55),'M':(lambda:conga(55,.3),.52),'H':(lambda:conga(60,.8,15),.5),'s':(shaker,.62),'z':(shaker,.33),'h':(hat,.6),'w':(lambda:block(81),.26),'v':(lambda:block(76),.26)}
def groove(name,rows,gain=1):
    x=np.zeros(HALF+4000)
    for i,cell in enumerate(rows):
        for c in cell:
            if c=='.': continue
            y,v=KIT[c][0](),KIT[c][1]; a=int(RD*ROWT[i]/49.92); y=y[:len(x)-a]; x[a:a+len(y)]+=y*v*(1 if i%2==0 else .85)
    x=np.tanh(x[:HALF-40]*1.15); add(name,x,gain=gain); KICKS[name]=[i for i,c in enumerate(rows) if 'K' in c]
KICKS={}
groove('lite',['sL','z','s','zM','sr','z','sH','zM'],.62)
groove('a',['Ks','z','sM','zK','Ss','z','hL','zM'])
groove('b',['sK','zH','sK','zM','Ss','zM','hK','zv'])
groove('four',['Ks','zw','h','zM','KSs','zv','h','zKw'])
groove('fill',['KH','M','SL','SM','KH','SM','SL','SH'])
# ---------------------------------------------------------------- tonal: root at period 428 or 320
RC=CLK/428; RB=CLK/320
def bass():
    n=int(RC*.62); t=np.arange(n)/RC; f=f0(33); x=np.sin(T*f*t+1.1*np.exp(-t*9)*np.sin(T*f*t))+.6*np.sin(T*2*f*t)*np.exp(-t*4)+.35*np.sin(T*3*f*t)*np.exp(-t*7)+.15*np.sin(T*5*f*t)*np.exp(-t*12)
    return np.tanh(1.5*x)*np.minimum(1,t*300)*np.exp(-t*1.4)
add('bass',bass())
CH={'m':[45,52,55,60],'M':[45,52,59,61]}             # on A: minor seventh, and major with the ninth; no semitones inside... the ninth lies a tone below the third
def ep(m,t,v=1): f=f0(m); return v*(np.sin(T*f*t+1.5*np.exp(-t*3.2)*np.sin(T*f*t))+.4*np.sin(T*f*14*t)*np.exp(-t*22)*(f*14<RC*.45)+.35*np.sin(T*f*2*t)*np.exp(-t*4))
def chord(q):
    """a soft electric piano that turns into a pad; its last stretch is a seamless loop"""
    A=int(RC*.80)//2*2; L=int(RC*.72)//2*2; n=A+L; t=np.arange(n)/RC; x=np.zeros(n); w=np.arange(n)-A; dur=L/RC
    for k,m in enumerate(CH[q]): d=k*.014; x+=np.where(t>d,ep(m,np.maximum(t-d,0)),0)*np.exp(-np.maximum(t-d,0)*2.6)*[1,.8,.8,.9][k]
    pad=np.zeros(n)
    for m in CH[q]:
        for det in (-.45,.45):
            c=max(1,round(f0(m)*dur+det)); ph=rng.random()*T
            for z in range(1,11):
                if c*z/dur<RC*.42: pad+=np.sin(T*c*z*w/L+ph*z)/z/(1+(c*z/dur/1500)**2)
    pad*=.34*np.abs(x).max()/np.abs(pad).max(); fadein=np.clip(t/(A/RC),0,1)**1.3; x*=np.clip((A-np.arange(n))/(RC*.25),0,1); return x+pad*fadein,(A,L)
for q in 'mM': x,l=chord(q); add('ch'+q,x,loop=l)
def marimba(m,r,s):
    n=int(r*s); t=np.arange(n)/r; f=f0(m); x=np.sin(T*f*t)*np.exp(-t*6.5)+.36*np.sin(T*f*3.93*t)*np.exp(-t*26)+.12*np.sin(T*f*9.2*t)*np.exp(-t*60)*(f*9.2<r*.45)
    return (x+.10*norm(lp(rng.normal(size=n),2500,r))*np.exp(-t*160))*np.minimum(1,t*900)
add('mar',marimba(72,CLK/254,.34)); add('marh',marimba(82,CLK/214,.24))
def flute():
    """waves of 26 bytes; breath in the attack, a loop of 24 waves with a slow swell of the harmonics"""
    P=26; A=P*70; L=P*40; n=A+L; i=np.arange(n); w=i/P; r=f0(72)*P; t=i/r; e=np.clip(t/.055,0,1)**.8; sw=.5+.5*np.sin(T*(i-A)/L)
    x=np.sin(T*w)+(.30+.10*sw)*np.sin(2*T*w+.6)+(.16-.05*sw)*np.sin(3*T*w+.3)+.05*np.sin(4*T*w); air=norm(bp(rng.normal(size=n),f0(72)*1.6,f0(72)*6,r)); 
    return (x*e*(1+.18*np.exp(-t*14))+air*(.42*np.exp(-t*26)+.035*np.clip((A-i)/(A*.4),0,1)))*1.,(A,L)
x,l=flute(); add('flu',x,loop=l,gain=.95,kick=2)
def swell(up):
    n=int(RC*2.1 if up else RC*1.1); t=np.arange(n)/n; x=rng.normal(size=n); y=sum(bp(x,f,f*1.7,RC)*np.exp(-((t if up else 1-t)*3-k)**2*2.2) for k,f in enumerate((350,800,1700,2300))); return y*(t**1.6 if up else (1-t)**2.2*np.minimum(1,t*400))
add('rise',swell(1),gain=.8); add('wash',swell(0),gain=.9)
def bird():
    r=CLK/214; n=int(r*.42); t=np.arange(n)/r; x=np.zeros(n)
    for a,d,f1,f2 in ((0,.09,2600,3500),(.12,.07,3400,2700),(.21,.05,3700,3900),(.28,.12,3300,2300)): u=np.clip((t-a)/d,0,1); g=np.where((t>a)&(t<a+d),np.sin(np.pi*u)**2,0); x+=g*np.sin(T*np.cumsum(f1+(f2-f1)*u+120*np.sin(T*34*t))/r)
    return x
add('bird',bird(),gain=.6)
# ---------------------------------------------------------------- score
BARS=103; NAMES={n:i+1 for i,n in enumerate(ORDER)}; cells=[[[0,255,0] for _ in range(4)] for _ in range(BARS*16+16)]
ROOT={'bass':(33,428),'chm':(45,428),'chM':(45,428),'mar':(72,254),'marh':(82,214)}
FIX={'lite':320,'a':320,'b':320,'four':320,'fill':320,'rise':428,'wash':428,'bird':214}
def play(c,row,ins,vol,m=None):
    if ins=='mar' and m>=80: ins='marh'
    if ins in FIX: p=FIX[ins]
    elif ins=='flu': p=round(CLK/(26*f0(m)))
    else: r,q=ROOT[ins]; p=round(q*2**((r-m)/12))
    assert 124<=p<=1100,(ins,m,p); cells[row][c]=[NAMES[ins],vol,p]
def setv(c,row,v):
    if cells[row][c][0]==0: cells[row][c][1]=v
Am,Dm,Em,F_,C_,G_=(33,'m',45),(38,'m',50),(40,'m',52),(41,'M',41),(36,'M',48),(43,'M',43)
HA=[Am,F_,C_,G_]; HB=[Dm,Am,F_,G_]
# The theme, written out: a note is held, then it changes. (row, note)
TUNE={'A1':[[(0,76),(6,74),(8,72),(12,74)],[(0,72),(6,69),(8,72)],[(0,76),(6,79),(8,76),(12,74)],[(0,74),(6,71),(8,74)]],
 'A2':[[(0,76),(3,79),(6,81),(10,79),(12,76)],[(0,77),(6,74),(8,72)],[(0,76),(6,74),(8,79)],[(0,74),(6,69),(8,71)]],
 'B1':[[(0,81),(6,79),(8,77),(12,74)],[(0,76),(6,72),(8,76)],[(0,77),(3,79),(6,81),(12,77)],[(0,79),(6,74),(8,79)]],
 'B2':[[(0,81),(6,84),(8,81),(12,77)],[(0,79),(6,76),(8,72)],[(0,72),(6,74),(8,77),(12,79)],[(0,81),(6,79),(8,74)]],
 'E':[[(0,76),(6,74),(8,72)],[(0,72),(6,69),(8,72)],[(0,69)]]}
HARM={'A1':HA,'A2':HA,'B1':HB,'B2':HB,'E':[Am,F_,Am]}
FORM='A1 A1 A2 A1 A2 B1 B1 B2 B2 A1 A2 B1 B2 A1 A2 B1 B1 B2 A2 A1 B2 A1 A2 A1 A2 E'.split()          # four bars each, from bar 0
PLAN=[(p,i) for p in FORM for i in range(len(TUNE[p]))]; assert len(PLAN)==BARS,len(PLAN)
def harmony(b): p,i=PLAN[b]; return HARM[p][i]
def drums(b,k,v=58):
    if k:
        for h,g in enumerate(k.split()):
            if g=='-': continue
            r=b*16+h*8; play(0,r,g,v)
            for i in KICKS[g]: KICKROWS.add(r+i)
KICKROWS=set()
def bassl(b,style,v=58):
    root,q,_=harmony(b); r=b*16
    for i,o in {0:[(0,0),(10,0)],1:[(0,0),(3,0),(6,12),(8,0),(11,7),(14,12)],2:[(i,[0,0,12,0,7,0,12,7][i//2]) for i in range(0,16,2)]}[style]:
        m=root+o; m-=12*(m>48); play(1,r+i,'bass',v*4//5 if i in (0,8) else v*5//8,m)
def chords(b,v,style=0):
    _,q,m=harmony(b); r=b*16; v=min(64,v*3//2)
    if style==0: play(2,r,'ch'+q,v,m)
    else:
        for i in {1:(0,6,11),2:(0,3,6,10,12)}[style]: play(2,r+i,'ch'+q,v if i==0 else v*3//4,m)
def melody(b,ins,v,up=0):
    r=b*16; p,k=PLAN[b]; t=TUNE[p][k]; v=v*7//8 if ins=='flu' else min(64,v*5//4)
    for n,(i,m) in enumerate(t):
        end=t[n+1][0] if n+1<len(t) else 16; play(3,r+i,ins,v if i%8==0 else v*7//8,m+up)
        if ins=='mar' and end-i>=5: play(3,r+i+3,ins,v//3,m+up)                     # an echo, only into silence
        if ins=='flu':
            for z in range(3,end-i): setv(3,r+i+z,max(v-(z-2)*v//14,v//3))
            if i+min(end-i,16)<=16 and end-i>=4: setv(3,r+end-1,v//4)
def arp(b,v,every=1):
    root,q,m0=harmony(b); r=b*16; n=sorted({(x-45+m0)%12+72 for x in CH[q]}); n=[x-12*(x>=82) for x in n]; n=sorted(set(n)); n=n+[n[0]+12]
    for i in range(0,16,every): play(3,r+i,'mar',[v,v//3,v*2//3,v//2][i%4],n[[0,2,1,3,2,4,3,1][i%8]%len(n)])
D={'low':'lite lite','main':'a b','drive':'four four','end':'a fill'}
for b in range(BARS):
    r=b*16; last=b%4==3
    if b<4:                                             # one held note, then it changes
        if b==0: play(3,r,'mar',62,76); play(3,r+3,'mar',14,76); play(3,r+8,'bird',28)
        chords(b,[20,26,32,34][b]); 
        if b==1: play(3,r+4,'mar',56,76); play(3,r+14,'mar',62,74); play(3,r+17+0,'mar',14,74)
        if b==2: play(3,r+14,'mar',62,72); 
        if b==3: play(3,r,'mar',20,72); play(3,r+4,'bird',24); play(3,r+12,'mar',62,74)
    elif b<8: drums(b,None if b<6 else D['low'],38); chords(b,32); melody(b,'mar',46)
    elif b<12: drums(b,D['low'] if b<10 else D['main'],50); chords(b,34); bassl(b,0,54); melody(b,'mar',50)
    elif b<20: drums(b,D['end' if b==19 else 'main']); chords(b,34,1); bassl(b,1); melody(b,'flu' if b>=16 else 'mar',46 if b>=16 else 50)
    elif b<24: drums(b,D['low'],40); chords(b,38); bassl(b,0,46); melody(b,'flu',40)
    elif b<32: drums(b,D['end' if last else 'main'],60); chords(b,36,1); bassl(b,1); melody(b,'flu',48)
    elif b<36: drums(b,D['low'] if b>33 else None,40); chords(b,38); arp(b,38,2 if b<34 else 1)
    elif b<44: drums(b,D['end' if last else 'drive'],60); chords(b,34,2); bassl(b,2); (arp(b,40) if b<40 else melody(b,'flu',46))
    elif b<48: drums(b,D['low'],50); chords(b,36,1); bassl(b,0); melody(b,'mar',50)
    elif b<52: chords(b,40); melody(b,'flu',40); drums(b,D['low'] if b>=50 else None,36)
    elif b<60: drums(b,D['end' if last else 'main'],58); chords(b,36,1); bassl(b,1); melody(b,'flu' if b>=56 else 'mar',48)
    elif b<64: drums(b,D['low'],40); chords(b,38); bassl(b,0,46); arp(b,36,2)
    elif b<72: drums(b,D['end' if last else 'main'],60); chords(b,36,1); bassl(b,1); melody(b,'flu',48)
    elif b<76: drums(b,D['end' if last else 'drive'],60); chords(b,36,2); bassl(b,2); arp(b,42)
    elif b<84: drums(b,D['end' if last else 'drive'],62); chords(b,36,2); bassl(b,2,60); melody(b,'flu',50)
    elif b<92: drums(b,D['end' if last else 'main'],62); chords(b,38,1); bassl(b,1,60); melody(b,'flu' if b>=88 else 'mar',52)
    elif b<100: drums(b,D['low'] if b<98 else None,40); chords(b,36); bassl(b,0,46) if b<98 else None; melody(b,'mar' if b<96 else 'flu',46 if b<96 else 38)
    elif b<102: chords(b,32-(b-100)*6); melody(b,'mar',40-(b-100)*8)
    else: play(2,r,'chm',24,45); play(3,r,'mar',34,69); play(3,r+3,'mar',10,69); play(3,r+8,'bird',24); [setv(2,r+i,max(24-i*2,0)) for i in range(1,16)]; setv(0,r,0); setv(1,r,0)
    if b in (20,32,48,60,92): play(0,r,'wash',50); setv(1,r+(2 if b in (32,48) else 0),0) if b in (32,48) else None
    if b in (7,11,23,35,51,63): play(0,r+(8 if b!=7 else 0),'rise',44)
for b in (32,48,98):                                     # the bass falls silent
    if cells[b*16][1][0]==0: cells[b*16][1][1]=0
for b in (100,): cells[b*16][0][1]=0
# ---------------------------------------------------------------- checks: what sounds together
def sounding():
    bad=[]; now={1:None,2:None,3:None}; IDX={v:k for k,v in NAMES.items()}
    for r in range(BARS*16):
        for c in (1,2,3):
            i,v,p=cells[r][c]
            if i:
                n=IDX[i]; q=None
                if n in ROOT: m=ROOT[n][0]-12*np.log2(p/ROOT[n][1]); q=[round(m+x-45) for x in CH[n[-1]]] if n[:2]=='ch' else [round(m)]
                elif n=='flu': q=[round(69+12*np.log2(CLK/26/p/440))]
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
first=['mar','marh','chm','chM','bird']; ORDER=first+[n for n in ORDER if n not in first]
pcm=bytearray(4); INS=[None]*len(NAMES); split=0
for n in ORDER:
    d,l,k=SND[n]; off=len(pcm); pcm+=d; INS[NAMES[n]-1]=(off,off+l[0] if l else 0,len(d)//2,l[1]//2 if l else 2,k)
    if n=='bird': split=len(pcm)
(H/'data/snd0.bin').write_bytes(bytes(pcm[:split])); (H/'data/snd1.bin').write_bytes(bytes(pcm[split:]))
(H/'src/song.h').write_text('// generated by song/song.py. A volume of 128 more: there is a kick in the groove here\nstatic const Ins ins[]={'+','.join('{%d,%d,%d,%d,%d,0}'%i for i in INS)+'};\nstatic const Cell song[]={'+','.join('{%d,%d,%d}'%(c[0],(c[1]|128 if c[1]!=255 else 254) if len(c)>3 else c[1],c[2]) for r in cells for c in r)+'};\n')
print('snd0',split,'snd1',len(pcm)-split,{n:len(SND[n][0]) for n in ORDER})
