# 86 bars of 16 rows, 6 fields a row (125 bpm), E minor. Four voices:
# 0 drums (1 kick 2 snare 3 hat 4 crash), 1 bass (5), 2 lead (6 long, 7 plucked), 3 chords (8 minor, 9 major, 10 and 11: short stabs of them)
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def note(q): return N[q[0]]+(1 if '#' in q else 0)+12*int(q[-1])+1            # C0 = 1
E_=[(0,0)]*16
def drum(p): return [(0,0) if c=='.' else ({'K':(25,1),'S':(25,2),'h':(25,3),'C':(25,4),'k':(25,1)}[c]) for c in p]
def seq(p,i):                                                                # 'E2:3 -:1 ...' in rows
    r=[]
    for w in p.split():
        q,l=w.split(':'); l=int(l); r+=[(99,i) if q=='-' else (0,0) if q=='.' else (note(q),i)]+[(0,0)]*(l-1)
    assert len(r)==16,(len(r),p); return r
CH=dict(Em=('E1',0),C=('C2',1),Am=('A1',0),Bm=('B1',0),D=('D2',1),G=('G1',1))          # bass sounds two octaves lower, chords one, the lead one
def bass(c,k):
    if k==0: return list(E_)
    R=CH[c][0]; O=R[0]+str(int(R[-1])+1); P={1:f'{R}:16',2:f'{R}:2 .:1 {R}:3 {R}:2 {R}:2 {O}:2 {R}:2 {O}:2',3:f'{R}:1 .:1 {R}:1 {O}:1 .:1 {R}:1 {R}:1 {O}:1 {R}:1 .:1 {R}:1 {O}:1 .:1 {R}:1 {O}:1 {R}:1',4:f'{R}:6 {R}:4 {O}:2 {R}:4'}[k]
    return seq(P,5)
def chord(c,k):
    R,M=CH[c]; R=R[0]+('2' if R[0] in 'CDE' else '1'); 
    if k==0: return list(E_)
    if k==1: return seq(f'{R}:16',8+M)
    if k==2: return seq(f'.:2 {R}:4 {R}:4 {R}:6',10+M)
    return seq(f'{R}:3 {R}:3 {R}:4 {R}:3 {R}:3',10+M)
def arp(c):
    T={'Em':('E3','G3','B3','E4'),'C':('E3','G3','C4','E4'),'Am':('E3','A3','C4','E4'),'Bm':('F#3','B3','D4','F#4'),'D':('F#3','A3','D4','F#4'),'G':('G3','B3','D4','G4')}[c]
    return seq(' '.join(f'{T[int(i)]}:1' for i in '0231021302310213'),7)
A=[seq(x,6) for x in ('E3:3 G3:3 B3:4 A3:2 G3:2 F#3:2','G3:3 E3:3 C4:4 B3:4 G3:2','A3:3 C4:3 E4:4 D4:2 C4:2 A3:2','B3:3 D4:3 F#3:6 -:4')]
B=[seq(x,6) for x in ('E4:6 D4:2 B3:4 G3:4','C4:6 B3:2 G3:4 E3:4','D4:6 C4:2 A3:4 F#3:4','B3:4 A3:2 G3:2 E3:8')]          # over Em C D Em
Bc=['Em','C','D','Em']
S=[seq(x,6) for x in ('E3:8 B3:8','C4:8 G3:8','A3:8 E4:8','D4:6 B3:2 F#3:8')]
P=['Em','C','Am','Bm']; X=list(E_); OFF=[(99,6)]+E_[1:]
beat='K...h...K...h.h.'; roc='K..hS.h.K.KhS.hh'; hard='K.hKS.h.KhK.S.hK'; four='K.h.K.h.K.h.K.h.'; fill='K..hS.h.S.S.SSSS'; crash=lambda p:'C'+p[1:]
song=[]
def part(ch,d,b,l,c):
    if l is None and not (song and any(v[1]==6 for v in song[-1][2])): OFFq=X
    else: OFFq=OFF
    for i,x in enumerate(ch): song.append([drum(d[i%len(d)]),bass(x,b),(X if i else OFFq) if l is None else arp(x) if l=='arp' else l[i%len(l)],chord(x,c),arp(x) if l in (A,B) else X])
o='.'*16
part(P,['K...............',o,'K...............','K.......K.....K.'],0,None,1)                       # 0  LATENT is written
part(P,['K.......K.......'],0,S,1)                                                                    # 4
part(P,[beat],0,None,1); part(P*2,[four,four,four,four,crash(four),four,four,fill],2,None,1)          # 8  the head
part(['C','D'],[crash(o),'K.......K.K.SSSS'],1,[S[1],S[3]],1)                                         # 20 a breath
part(P,[crash(roc),roc,roc,fill],2,None,3)                                                            # 20 the hall, the title
part(P*2,[crash(roc),roc,roc,roc,roc,roc,roc,fill],2,A,1)                                             # 24 tunnel
part(P*2,[crash(four),roc,roc,roc,roc,roc,roc,fill],3,'arp',3)                                        # 32 the wall
part(P,[crash(o),o,beat,'K.K.K.K.S.S.SSSS'],1,S,1)                                                    # 40 the head again, quiet
part(P*2,[crash(hard),hard,hard,hard,hard,hard,hard,fill],3,'arp',3)                                  # 44 trench
part(Bc*2,[crash(four),roc,roc,roc,roc,roc,roc,fill],3,B,2)                                           # 52 ring
part(P*2,[crash(hard),hard,hard,fill,crash(hard),hard,hard,fill],3,A,3)                               # 60 overload
part(Bc*2,[crash(roc),roc,roc,roc,roc,roc,roc,fill],2,B,1)                                            # 68 knot
part(P,[crash(beat),beat,beat,beat],1,S,1); part(['Em','Em'],[crash(o),o],1,None,1)                   # 76 credits
part(['Em','Em'],[o],0,None,0)                                                                        # 82 dark
BARS=len(song); assert BARS==86,BARS
pats=[]; order=[]
for bar in song:
    for ch in bar:
        ch=tuple(ch)
        if ch not in pats: pats.append(ch)
        order.append(pats.index(ch))
print(len(pats),'patterns'); s+=f'#define BARS {BARS}\n'
tab('pats','u8',[v[0] for p in pats for v in p]); tab('pati','u8',[v[1] for p in pats for v in p]); tab('order','u8',order)
tab('periods','u16',[3546895/(32*65.4064*2**(i/12)) for i in range(12)])
# strong beats must not clash: a semitone between lead and chord
T={'Em':(4,7,11),'C':(0,4,7),'Am':(9,0,4),'Bm':(11,2,6),'D':(2,6,9),'G':(7,11,2)}
