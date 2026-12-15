"""Flywheel. 40 bars at PAL speed 5, 16 steps to a bar."""
import numpy as np
from pathlib import Path
out=open(Path(__file__).parent/'src'/'song.h','w')
def array(name,a,kind):
    print('static const',kind,name+'[]={',file=out)
    a=np.asarray(a).ravel()
    for i in range(0,len(a),24): print(','.join(map(str,a[i:i+24]))+',',file=out)
    print('};',file=out)
rng=np.random.default_rng(5505)
pi=np.pi
sin=np.sin
exp=np.exp
rate=3546895/330
t=np.arange(2544)/rate
noise=rng.uniform(-1,1,len(t))
bright=np.diff(noise,prepend=0)/2
steel=sum(sin(2*pi*t*hz) for hz in (2270,3011,4345,3913,5112,4884))/5
kick=np.tanh(2.4*sin(2*pi*(51.91*t+3.45*(1-exp(-58*t)))))*exp(-11*t)+.19*bright*exp(-99*t)
snare=(.66*noise+.38*sin(2*pi*(185*t+.72*(1-exp(-75*t))))+.3*steel)*exp(-17*t)
hat=(.86*bright+steel)*exp(-44*t)
clang=(sin(t*2*pi*622+4*exp(-20*t)*sin(t*2*pi*937))+.28*noise)*exp(-18*t)
samples=[];lengths=[]
def add(w,n,bits=127):
    w=w[:n]*np.minimum(1,np.arange(n)[::-1]/60)
    v=np.round(w*bits/np.max(abs(w)))*(127//bits)
    samples.extend(v.astype(int));lengths.append(n)
add(kick,2544,63)
add(snare,1952,63)
add(hat,932,31)
add(clang,1456,63)
def wave(n,partials):
    w=np.zeros(n)
    for k,v in partials.items():w+=v*sin(2*pi*np.arange(n)*k/n)
    samples.extend(np.rint(w*126/max(abs(w))).astype(int));lengths.append(n)
# Bass filter positions and lead timbres. Harmonics stay below Nyquist.
wave(128,{1:1,2:.29,3:.11})
wave(128,{1:1,2:.5,3:.27,4:.32,6:.16,7:.11})
wave(128,{1:1,2:.48,4:.32,5:.34,8:.26,9:.18,10:.22,13:.19})
wave(40,{1:1,2:.6,3:.28,4:.2,6:.12,8:.08})
wave(40,{1:1,3:.53,5:.29,6:.09,7:.16})
wave(512,{8:1,10:.68,12:.65,16:.42,20:.25,24:.2})
wave(640,{10:1,12:.68,15:.65,20:.42,24:.25,30:.2})
wave(40,{1:1,4:.45,7:.23})
# Reverse grinding brake and a detuned, struck C# minor triad.
u=np.arange(3600)/rate
brake=sin(2*pi*(311*u+919*u*u)+2.35*sin(2*pi*932*u))
brake=(brake+.65*rng.uniform(-1,1,len(u)))*(u/u[-1])**2
add(brake,3600,63)
u=np.arange(3200)/rate
stab=sum(sin(2*pi*u*f*d*h)/h for f in (138.59,164.81,207.65) for d in (.991,1.008) for h in range(1,8))
add(np.tanh(stab*.34)*exp(-9*u),3200,127)
array('pcm',samples,'s8')
array('lengths',lengths,'u16')
events=[]
def note(k,pitch=0,vel=45,fx=0):
    cyc=8 if k==9 else 10 if k==10 else 1
    per=330 if k<4 or k==12 else round(330*2**((37-pitch)/12)) if k==13 else round(3546895*cyc/(lengths[k]*440*2**((pitch-69)/12)))
    assert 124<=per<4096,(k,pitch,per)
    return [per+k*4096,vel+fx*256]
# The bass walks down through the flattened second to a C# pedal.
roots=[37,37,38,35,37,37,33,35,37,40,38,35,33,35,37,37,
       30,33,37,35,30,33,37,32,37,37,38,35,33,35,37,40,37,33,38,35,37,35,33,37]
hook=[[61,68,73,71,68,64],[57,64,69,68,64,61],[62,69,74,73,69,66],[59,66,71,69,66,63]]
for bar,root in enumerate(roots):
    scene=bar//4
    for i in range(16):
        ch=[[0,0] for _ in range(4)]
        # Left kick and ratchet, right bass. A short fill announces every fourth bar.
        if scene not in (0,4,9) or bar in (3,19,36):
            if i%4==0 or (bar%4==3 and i in (11,14)):
                ch[0]=note(0,0,63)
            elif i%4==2:ch[0]=note(2,0,42)
            elif i in (3,13) and scene in (3,5,8):ch[0]=note(2,0,23)
        elif i in (0,10):ch[0]=note(3,0,38)
        if i in ([0,6,12] if scene in (0,4,9) else [0,2,3,6,7,9,10,12,14]):
            k=[4,5,5,6,4,6,5,6,6,4][scene]
            if i in (3,7,14):k=6
            ch[1]=note(k,root+(12 if i in (3,7) else 7 if i==14 else 0),49 if i in (2,6,10,14) else 39,1)
        if scene not in (0,4,9) and i in (4,12):
            ch[2]=note(1,0,54)
        elif scene in (3,7) and i in (1,5,8,11,15):ch[2]=note(3,0,39)
        elif i in ([0,8] if scene in (0,4,9) else [2,6,10,14]):
            ch[2]=note(10 if root in (37,30,32) else 9,root+12,36 if scene in (0,4,9) else 32,2)
        elif scene in (2,5,8) and i%2:ch[2]=note(2,0,20)
        if scene in (2,5,6,8):
            pattern=[0,3,6,8,11,14]
            if i in pattern:
                row={37:0,33:1,38:2,35:3}.get(root,0)
                j=pattern.index(i)
                pitch=hook[row][j]
                ch[3]=note(7 if scene in (5,8) else 8,pitch,41 if j%2==0 else 31,3 if i==6 else 4)
            elif i in (5,13):ch[3]=note(11,hook[bar%4][1],14,4)
        elif scene in (0,4,9):
            if i in (0,6,10):ch[3]=note(11,root+24+[7,12,15][[0,6,10].index(i)],35 if i==0 else 22,2)
        elif i in (0,3,6,10,13):
            ch[3]=note(8,root+24+(7 if i in (3,10) else 0),31,4)
        if bar%4==3 and i>=12 and scene!=9:
            ch[2]=note(1,0,20+10*(i-12))
        if bar in (15,19,31) and i>=14:ch=[[0,0] for _ in range(4)]
        if bar in (3,15,19,27,31,35) and i>=12:
            ch[3]=note(12,0,45) if i==12 else [0]*2
        if scene in (1,3,6,8) and root in (37,30,32) and 5<=i<9:
            ch[2]=note(13,root,46) if i==5 else [0]*2
        if bar in (4,20,32,39) and i==0:ch[2]=note(13,root,54)
        if bar==39 and i>0:ch=[[0,0] for _ in range(4)]
        events.extend(ch)
array('steps',events,'u16')
print(len(samples),'bytes of samples')

