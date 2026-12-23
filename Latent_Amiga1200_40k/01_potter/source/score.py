# The score: 68 bars of 16 rows, 6 frames a row (125 bpm), D dorian. Four voices, all things made of clay.
# instruments: 1 udu (clay drum) low, 2 udu tap, 3 shaker (grog in a jar), 4 mallets on cups, 5 jug bass, 6 ocarina, 7 cup clink, 8 bell
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def note(s): return N[s[0]]+12*int(s[1])+1                           # C0 = 1 = 65 Hz
E_=[(0,0)]*16
CH=dict(Dm=('D','F','A','C'),F=('F','A','C','E'),C=('C','E','G','D'),G=('G','B','D','A'),Am=('A','C','E','G'),Em=('E','G','B','D'))
def bass(c,k):
    r=CH[c][0]; f=CH[c][2]; lo=lambda q: q+('0' if q in 'GAB' else '1'); L=lo(r); H=lo(f); r2=list(E_)
    P={1:[(0,L)],2:[(0,L),(6,L),(10,H)],3:[(0,L),(3,L),(6,L),(10,H),(12,L),(14,L)]}[k]
    for p,q in P: r2[p]=(note(q),5)
    return r2
def drum(k):
    r=list(E_); P={0:'................',1:'U.......U.......',2:'U..s..s.U..sT.s.',3:'U.sTs.U.s.UsT.sT',4:'U.sTsU.TU.sTsTTT',5:'s...s...s...s...'}[k]
    for i,c in enumerate(P):
        if c!='.': r[i]={'U':(13 if i<8 else 15,1),'T':(27,2),'s':(37,3)}[c]
    return r
def mall(c,k):
    a=CH[c]; v=[a[0]+'2',a[1]+'2',a[2]+'2',a[3]+'2']; v=[note(q) for q in v]; v=[q if q>=note('D2') else q+12 for q in v]; v.sort()
    P={0:'................',1:'0...2...1...2...',2:'0.2.1.3.2.1.2.3.',3:'0213.213021.3213',4:'0.0.2..3..1.2...'}[k]
    return [(0,0) if ch=='.' else (v[int(ch)],4) for ch in P]
def tune(s):                                                            # 'D2:4 F2:2 -:2' in rows
    r=[]
    for w in s.split():
        q,l=w.split(':'); l=int(l); r.append((99,6) if q=='-' else (note(q),6)); r+= [(0,0)]*(l-1)
    assert len(r)%16==0,(len(r),s); return [r[i:i+16] for i in range(0,len(r),16)]
T1=tune('D3:6 C3:2 A2:4 F2:4  A2:6 G2:2 F2:4 A2:4  G2:6 E2:2 C2:4 E2:4  D2:12 -:4')
T2=tune('A2:3 C3:3 D3:6 -:4  F3:3 E3:3 C3:6 -:4  E3:3 D3:3 C3:4 G2:6  B2:4 A2:4 G2:4 -:4')
T3=tune('D3:2 F3:2 A3:4 G3:2 F3:2 D3:4  C3:2 F3:2 A3:4 G3:4 F3:4  E3:2 G3:2 C3:4 D3:2 E3:2 G3:4  D3:6 B2:2 A2:4 G2:4')
# the two faces: left one asks, right one answers a third or a fifth away
F1=tune('A2:2 C3:2 E3:4 -:8  F3:2 E3:2 C3:4 -:8  G2:2 C3:2 E3:4 -:8  D3:2 B2:2 G2:4 -:8')
F2=tune('-:8 A2:2 C3:2 E3:2 -:2  -:8 C3:2 A2:2 F2:2 -:2  -:8 E3:2 D3:2 C3:2 -:2  -:8 D3:2 E3:2 D3:2 -:2')
song=[]
def part(ch,b,d,m,t=None,t2=None):
    for i,c in enumerate(ch): song.append([drum(d[i%len(d)]),bass(c,b) if b else list(E_),mall(c,m) if t2 is None else t2[i%4],t[i%len(t)] if t else [(99,6)]+E_[1:]])
I=['Dm','F','C','G']; J=['Am','F','C','G']
part(['Dm','Dm','F','G'],1,[0,1,1,1],0); part(I,1,[1,2],1)                                      # 8  lump
part(I,2,[2,2,2,3],2); part(I,2,[2,3],2,T1)                                                     # 16 first pots
part(['Dm','Dm','G','G'],1,[5],1); part(I,2,[2],3,T1)                                           # 24 logo
part(['Dm','F','Dm','C'],1,[1],4); part(['Dm','F','G','G'],2,[2,3],4,T2)                        # 32 kiln
part(I,3,[3,3,3,4],3); part(I,3,[3,3,3,4],3,T3); part(I,3,[3,4],3,T3)                           # 44 glazes
part(['Am','F'],1,[5],1); part(['C','G','Am','F'],2,[2],0,F1[2:]+F1[:2],F2[2:]+F2[:2]); part(['C','G'],1,[5,0],1,F1[2:]) # 52 faces: they talk, then they kiss
part(I,2,[2,3],2,T2); part(I,3,[3,4],3,T3)                                                      # 60 metals
part(I,3,[4],3,T1); part(['Dm','G','Dm','Dm'],1,[1,1,0,0],1)                                    # 68 end
for b in (52,54,56,58,64): song[b][3][0]=(note('D2'),8)
song[67]=[list(E_),[(note('D1'),5)]+[(0,0)]*15,[(note('D2'),4)]+[(0,0)]*15,[(note('A2'),8)]+[(0,0)]*15]
assert len(song)==68
pats=[]; order=[]
for bar in song:
    for ch in bar:
        ch=tuple(ch)
        if ch not in pats: pats.append(ch)
        order.append(pats.index(ch))
print(len(pats),'patterns'); assert len(pats)<256
tab('pats','u8',[v for p in pats for q in p for v in (q[0],)]); tab('pati','u8',[v for p in pats for q in p for v in (q[1],)]); tab('order','u8',order)
tab('periods','u16',[3546895/(32*65.4064*2**(i/12)) for i in range(12)])
