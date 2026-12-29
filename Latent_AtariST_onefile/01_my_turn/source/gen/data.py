"""Figures, waves, cosine, font and music of MY TURN. Writes source/src/gen_data.inc and checks the cycle budget.
Run: python3 source/gen/data.py   (needs numpy)"""
import math, os, re
import numpy as np
from font import GLYPHS, table
pi=math.pi; S=252; N=1008
out=[]
def b(lbl,arr,sz='b'):
    out.append(f'{lbl}:')
    arr=[int(v) for v in arr]
    for i in range(0,len(arr),16): out.append(f'\t.dc.{sz} '+','.join(str(v) for v in arr[i:i+16]))
    if sz=='b': out.append('\t.even')
u=np.arange(N)/N; a=2*pi*u; v2=2*u-1
# name, r, y, ph, flow(idx/frame, multiple of nothing), M, wave, wavespeed(words/pair), palette(bg,front,back,both)
# The two colours belong to the threads: dots 0, 2, 4 ... of a ring are in plane 0, the others in plane 1. In 4 frames a ring
# turns by one dot, so then the colours are exchanged in the palette. A closed surface needs an even number of dots of twist.
F=[ # name, radius, height, twist, flow (quarter rings per frame), dots per ring, wave, its speed, palette: background, two threads, both
 ('VORTEX',88+55*np.cos(a),74*np.sin(a),20*np.sin(a)+16*10*u,6,64,1,4,(0x001,0x741,0x056,0x776)),
 ('VASE',84+54*np.cos(v2*pi*1.5),76*v2,v2*210,0,64,1,4,(0x001,0x067,0x726,0x777)),
 ('KNOT',88+54*np.sin(2*a),78*np.sin(a),16*8*u+20*np.cos(a),5,64,1,-4,(0x001,0x770,0x427,0x777)),
 ('RIPPLE',8+146*u**.9,0*u,u*300,0,64,2,-4,(0x001,0x057,0x164,0x677)),
 ('SPHERE',90*np.sin(pi*(u+.5/N))**.9,-80*np.cos(pi*(u+.5/N)),u*330+30*np.sin(3*pi*u),0,64,1,6,(0x001,0x730,0x537,0x776)),
 ('CROWN',90+32*np.cos(a)+21*np.cos(3*a),70*np.sin(a)-14*np.sin(3*a),16*10*u,6,64,0,0,(0x001,0x472,0x067,0x777)),
 ('HOURGLASS',np.sqrt(38**2+(135*v2)**2),78*v2,v2*260,0,64,1,-4,(0x001,0x725,0x166,0x777)),
 ('FINALE',89+44*np.cos(a)+7*np.cos(5*a),76*np.sin(a)+3*np.sin(6*a),16*13*u+30*np.sin(2*a),4,128,1,4,(0x001,0x741,0x056,0x776)),
]
ct=np.cos(2*pi*np.arange(1024)/1024)
WAVES=[(0,252),(9,126),(76,168)]
def wave(i):
    A,P=WAVES[i]; return np.rint(A*np.sin(2*pi*np.arange(P)/P)).astype(int)
def count(r,ph,fl,M):
    st=1024//M;res=[]
    for k in range(4):
        W=0
        for s in range(S):
            i=(4*s+k*fl)%N; o=(ph[i]+k*st//4)%st; c=r[i]*ct[o+st*np.arange(M)]
            x=160+(np.sign(c)*np.floor(np.abs(c)+.5)).astype(int); W+=len(set(x>>4))
        res.append(W)
    return res
info=[]
hdr=[]
for i,(n,r,y,ph,fl,M,w,ws,pal) in enumerate(F):
    r=np.rint(r).astype(int); y=np.rint(y).astype(int); ph=np.rint(ph).astype(int)%(2048//M)
    assert r.min()>=0 and r.max()<=155, n
    assert abs(y).max()+WAVES[w][0]<=91, (n,abs(y).max())
    c=count(r,ph,fl,M); info.append((n,S*M,c)); 
    worst=63200+2*(11200+2736+32*max(c))+15000+2*1900
    print(f'{n:9s} {S*M} dots, ORI.L/frame {c}, est. worst pair cycles incl. transition {worst} of 320512')
    hdr.append(f'\t.dc.l fr{i},fh{i},fy{i},fw{w},msga{i},msgb{i}\n\t.dc.w {fl},{1024//M},{ws*2},{WAVES[w][1]*2},'+','.join(str(p) for p in pal))
    b(f'fr{i}',r); b(f'fh{i}',ph); b(f'fy{i}',y)
for i,(A,P) in enumerate(WAVES):
    w=wave(i); b(f'fw{i}',[w[j%P]*8 for j in range(P+S)],'w')
tot={n:(d,max(c)) for n,d,c in info}
msgb=['ONE INSTRUCTION SETS 5 DOTS, 2 COLOURS','4 FRAMES OF CODE, THEN COLOURS SWAP','THE SURFACE FLOWS THROUGH ITSELF',
 'X IS IN THE CODE, Y IS IN A TABLE','THE NEXT CODE IS BUILT IN SPARE TIME','T = RASTER TIME    SPACE = EXIT',
 'THANKS AN COOL, AYOROS AND HEMOROIDS','32256 = 4 X 8064        YOUR TURN...']
for i,(n,d,c) in enumerate(info):
    l=f'{n}'; r=f'{d} DOTS  {(max(c)*32+36*76)/d:.1f} CYCLES/DOT'
    s=l+' '*(40-len(l)-len(r))+r; assert len(s)==40
    out.append(f'msga{i}:\t.ascii "{s}"\n\t.dc.b 0'); m=msgb[i].center(40); assert len(m)==40,m
    out.append(f'msgb{i}:\t.ascii "{m}"\n\t.dc.b 0')
out.append('\t.even\nfigs:'); out+=hdr
# quarter cosine 0..256 in 0.16 (1.0 -> 65535)
b('qcos',[min(65535,round(65536*math.cos(2*pi*i/1024))) for i in range(257)],'w')
ein=[.04,.13,.29,.5,.73,.92,1,.95,.88,.85,.87,.92,.97,1,.99,1]
eout=[1,.99,.96,.9,.82,.72,.6,.48,.36,.26,.17,.1,.05,.02,0,0]
b('ease_in',[round(65536*e) for e in ein],'l'); b('ease_out',[round(65536*e) for e in eout],'l')
# ---- music: rows of (bass, chord, lead, drum), 5 VBL per row ----
NN={n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}
def nt(s): return 0 if s in('.','') else 255 if s=='-' else 12*(int(s[-1])+1)+NN[s[:-1]]
CH={'Am':('A',0,3,7),'F':('F',0,4,7),'C':('C',0,4,7),'G':('G',0,4,7),'Dm':('D',0,3,7),'E':('E',0,4,7),'Em':('E',0,3,7)}
P1='Am F C G Am F Dm E'.split(); P2='F G Am Am F G C E'.split()
M1=['E5 . . D5 . . C5 . D5 . E5 . A4 . . .','C5 . . A4 . . C5 . F5 . E5 . C5 . . .','E5 . . D5 . . E5 . G5 . . . E5 . D5 .','D5 . . B4 . . G4 . B4 . D5 . G5 . . .',
    'A5 . . G5 . . E5 . D5 . E5 . C5 . . .','C5 . D5 . E5 . F5 . . . E5 . C5 . . .','D5 . . F5 . . A5 . . . G5 . F5 . . .','E5 . . . G#5 . . . B5 . . . - . . .']
M2=['A5 . . . . . G5 . A5 . . . C6 . . .','B5 . . . . . A5 . G5 . . . D5 . . .','E5 . . . . . D5 . E5 . . . A5 . . .','. . . . G5 . E5 . D5 . C5 . A4 . . .',
    'A5 . . . . . G5 . F5 . . . C5 . . .','D5 . . . . . E5 . G5 . . . B5 . . .','C6 . . . B5 . . . G5 . . . E5 . . .','E5 . G#5 . B5 . E6 . - . . . - . . .']
chords=[];rows=[]
def bar(ch,lead,drums,bass,fill=False):
    root,*iv=CH[ch]; rn=NN[root]
    base=36+rn-(12 if rn>=9 else 0)      # around 55..100 Hz
    if base<33: base+=12
    key=[(60+(rn+i)%12) for i in iv]
    key.sort()
    if key not in chords: chords.append(key)
    ld=lead.split() if lead else ['.']*16
    for s in range(16):
        bn=0
        if bass==1 and s in(0,3,6,8,11,14): bn=base+(12 if s in(6,14) else 0)
        if bass==2 and s%2==0: bn=base+(12 if s%4==2 else 0)
        if bass==3 and s==0: bn=base
        c=chords.index(key)+1 if s%2==0 and (s in(0,4,6,10,12) or bass!=1) else 0
        d=0
        if drums>=1 and s%4==0: d=1
        if drums>=2 and s%8==4: d=2
        if drums>=2 and s%4==2: d=3
        if drums>=3 and s%4 in(1,3) and s%8!=1: d=3
        if fill and s>=12: d=2
        rows.extend([bn,c,nt(ld[s]),d])
def sec(P,Mel,drums,bass):
    for i in range(8): bar(P[i],Mel[i] if Mel else None,drums,bass,i==7 and drums>0)
for i in range(4): bar(['Am','F','C','E'][i],None,0,3)          # intro: 4 bars
introlen=len(rows)
sec(P1,None,2,1); sec(P1,M1,2,1); sec(P2,M2,3,2); sec(P1,None,1,3)
sec(P2,M2,2,1); sec(P1,M1,3,2); sec(P1,None,2,1); sec(P2,M2,3,2)
b('song',rows); out.append('songend:'); out.append(f'\t.equ SONGLOOP,{introlen}')
b('chords',sum(([*c,0] for c in chords),[]))
b('periods',[min(4095,round(125000/(440*2**((n-69)/12)))) for n in range(100)],'w')
b('font',table())
here=os.path.dirname(os.path.abspath(__file__)); cards=open(os.path.join(here,'../src/main.s')).read()
for t in re.findall(r'\.ascii\s+"((?:[^"\\]|\\.)*)"',cards+'\n'.join(out)):
    assert t=='DBG!' or not set(t.replace('\\','')) - set(GLYPHS) - {' '}, f'the font has no such character: {t}'
open(os.path.join(here,'../src/gen_data.inc'),'w').write('\n'.join(out)+'\n')
