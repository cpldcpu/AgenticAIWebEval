# Writes song.inc (music, instruments, note table) and cols.bin (three colours for the balls, 64 steps). Usage: python3 song.py
import colorsys, numpy as np
out=''
# music: 125 bpm, 6 frames a step, 16 bars of 16 steps
S=6; names=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def n(s): 
    k=names[s[0]]; i=1
    if s[1]=='#': k+=1;i=2
    if s[1]=='b': k-=1;i=2
    return k+12*int(s[i])
INS={}; mac=[]
def macro(name,rows,loop): INS[name]=(rows,loop)
macro('bass',[(14,12,0,0),(14,0,0,0),(13,0,0,0),(13,0,0,1),(12,0,0,1),(12,0,0,0),(11,0,0,0),(10,0,0,0),(9,0,0,0),(8,0,0,0)],2)
macro('kick',[(15,30,0x05,0),(15,19,0,0),(15,12,0,0),(14,7,0,0),(13,3,0,0),(12,0,0,0),(10,-2,0,0),(7,-3,0,0),(0,0,0,0)],1)
macro('snare',[(15,31,0x06,0),(14,24,0x08,0),(13,0,0x8A,0),(11,0,0x8B,0),(9,0,0x8C,0),(7,0,0x8D,0),(5,0,0x8E,0),(3,0,0x8F,0),(0,0,0,0)],1)
macro('hat',[(9,0,0x81,0),(5,0,0x81,0),(2,0,0x81,0),(0,0,0,0)],1)
for nm,(p,q) in dict(min=(3,7),maj=(4,7),mi1=(5,9),ma1=(5,8)).items():
    ar=[0,p,q,12]; v=[12,11,10,10,9,9,8,8,8,7,7,7]
    macro('a'+nm,[(v[i],ar[i%4],0,0) for i in range(12)],4)
macro('lead',[(12,12,0,0),(13,0,0,0),(13,0,0,0),(12,0,0,0),(12,0,0,0),(12,0,0,0),(11,0,0,0),(11,0,0,0)]+[(11,0,0,x) for x in (0,1,1,2,1,1,0,-1,-1,-2,-1,-1)],12)
macro('off',[(0,0,0,0)],1)
idx={k:i for i,k in enumerate(INS)}
chords=['A2 min','F2 maj','C3 maj','G2 maj','A2 min','F2 maj','D3 min','E3 maj']*2
A=[];B=[];C=[]
for bar,c in enumerate(chords):
    r,q=c.split(); r=n(r)
    pat=['k','b','B','h','s','b','B','b','k','k','B','b','s','b','B','h'] if bar%4!=3 else ['k','b','B','h','s','b','B','k','k','b','s','b','s','B','s','s']
    for x in pat: A.append((r if x=='b' else r+12 if x=='B' else 36,{'b':'bass','B':'bass','k':'kick','s':'snare','h':'hat'}[x],1))
    for l in (3,3,2,3,3,2): B.append((r+24 if r<33 else r+12+0,'a'+q,l))
mel=("A4 3 C5 3 E5 2 D5 2 C5 2 B4 4|A4 3 C5 3 F5 2 E5 4 C5 4|G4 3 C5 3 E5 2 G5 4 E5 4|D5 3 B4 3 G4 2 A4 2 B4 2 D5 4|"
     "E5 3 E5 3 A5 2 G5 2 E5 2 D5 4|C5 3 A4 3 C5 2 F5 4 E5 4|D5 3 F5 3 A5 2 G5 2 F5 2 D5 4|E5 6 D5 2 B4 4 G#4 4|"
     "A5 2 E5 1 A5 3 G5 2 E5 2 D5 2 E5 4|F5 2 C5 1 F5 3 E5 2 C5 2 A4 2 C5 4|G5 2 E5 1 G5 3 E5 2 D5 2 C5 2 E5 4|D5 3 G5 3 B5 2 A5 2 G5 2 D5 4|"
     "C5 2 E5 1 A5 3 B5 2 C6 4 B5 4|A5 3 F5 3 C5 2 F5 4 A5 4|F5 3 D5 3 A4 2 D5 4 F5 4|E5 4 G#5 4 B5 4 G#5 4")
for bar in mel.split('|'):
    t=bar.split(); assert sum(map(int,t[1::2]))==16,bar
    for a_,l in zip(t[::2],t[1::2]): C.append((n(a_),'lead',int(l)))
def ev(ch): return b''.join(bytes([a_,idx[i],l*S]) for a_,i,l in ch)+b'\xff'
assert sum(e[2] for e in A)==sum(e[2] for e in B)==sum(e[2] for e in C)==256
fo=open(out+'song.inc','w')
f16=[round(8021247/4/16/(440*2**((i-57)/12))) for i in range(110)]
P=lambda s:fo.write(s+'\n')
P('ptab:\t.dc.w\t'+','.join(str(min(4095,x)) for x in f16))
P('instab:\t.dc.l\t'+','.join('m_'+k for k in INS))
for k,(rows,l) in INS.items(): P(f'm_{k}:\t.dc.b\t'+','.join(f'{v},{s&255},{z},{x&255}' for v,s,z,x in rows)+f',255,{l*4},0,0')
for nm,c in zip('ABC',(A,B,C)): P(f'ev{nm}:\t.dc.b\t'+','.join(map(str,ev(c))))
P('\t.even'); fo.close()
def st(h,s,v):
    r=[int(round(c*7)) for c in colorsys.hsv_to_rgb(h%1,s,v)]; return r[0]<<8|r[1]<<4|r[2]
c=[]
for i in range(64):
    h=.6+.42*np.sin(2*np.pi*i/64); c+=[st(h,.9,.42),0x777,st(h+.04,.5,1)]
np.array(c,'>u2').tofile('cols.bin')
