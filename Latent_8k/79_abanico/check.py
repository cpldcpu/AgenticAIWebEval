"""Run from the intro directory. Reads the actual JS score, including rests and octave changes."""
import subprocess,json,numpy as np
from pathlib import Path
src=Path('src/main.js').read_text()
js=src[src.index('const score'):src.index('// END SCORE')]
h,data=json.loads(subprocess.check_output(['node','-e',js+'console.log(JSON.stringify([harmony,Array.from(score)]))']))
table=np.array(data).reshape(9,1024,4)
clock=table[8,:,0].astype(int)
assert np.all(np.diff(clock)>0) and clock[-1]<2**24
a=table[:8]
chords=dict(D=('Dm','D F A'),N=('A7/C#','A C# E G'),C=('Dm7/C','D F A C'),G=('G/B','G B D'),B=('Bb','Bb D F'),g=('Gm','G Bb D'),A=('A7','A C# E G'),E=('Em7b5','E G Bb D'),F=('F','F A C'),V=('C7','C E G Bb'),f=('F/A','F A C'),M=('D','D F# A'))
names='C C# D Eb E F F# G Ab A Bb B'.split()
inst='reed bow bass g1 g2 g3 heel clack low'.split()
assert len(h)==56
# Zero-based bar, instrument, sixteenth -> written note and next pitch.
turns={(b,0,12):(64,62) for b in (4,12,35,40,51,52)}
for b in (6,14,42):
 turns[b,0,4]=(76,77)
 turns[b,0,10]=(76,74)
turns.update({(8,0,0):(72,70),(9,0,0):(69,67),(16,0,4):(72,74),
              (18,0,14):(70,69),(20,1,6):(74,72),(46,0,14):(70,69)})
onsets=[np.flatnonzero((row[:,1]==np.arange(1024))&(row[:,3]>0)) for row in a]
delays=(0,520,0,0,436,872,0,304,0)
maximum=0
pitched=0
assert all(np.all(row[o,2]<=np.diff(np.r_[o,1024])) for row,o in zip(a,onsets))
for x in range(896):
 voices=[int(m) for m,s,l,w in a[:6,x] if w and x-s<l]
 if 640<=x<768 and a[0,x,1] not in (652,676,682) and x-a[0,x,1]<a[0,x,2]: voices.append(int(a[0,x,0])-12)
 assert not any(abs(m-n) in (1,13) for m in voices for n in voices), (x,voices)

count=0
for b,c in enumerate(h):
 chord,tones=chords[c]
 for x in range(b*16,b*16+16):
  if x==874: chord,tones=chords['A']
  rows=list(a[:,x])
  if 640<=x<768 and x not in (652,676,682): rows.append(rows[0]-[12,0,0,0])
  for i,(m,start,dur,v) in enumerate(rows):
   if v==0 or start!=x:continue
   count+=1
   assert dur>0 and 0<v<2
   msg=f'{b+1:2}.{x%16:02} {(clock[x]+delays[i])/48000:9.5f}s {chord:6} {("box" if i==7 and m<60 else inst[i]):5} {(np.interp(x+dur,np.arange(1024),clock)-clock[x])/48000:.3f}s v{v:.2f}'
   if i in (6,7):
    print(msg,'unpitched')
    continue
   m=int(m)
   name=names[m%12]
   exact=440*2**((m-69)/12)
   hz=np.float32(440)*np.exp2(np.float32((m-69)/12))
   increment=int(np.float32(hz*np.float32(2**32/48000)+np.float32(.5)))
   hz=increment*48000/2**32
   pitched+=1
   cents=1200*np.log2(float(hz)/exact)
   maximum=max(abs(cents),maximum)
   assert abs(cents)<.001 and hz*(18 if i in (0,1,8) else 25)<24000
   msg+=f' {name+str(m//12-1):4} {hz:9.4f} Hz {cents:+.6f} cents'
   if name not in tones.split():
    next_x=onsets[i%8][onsets[i%8]>x][0]
    target=int(a[i%8,next_x,0])
    if i==8:
     target-=12
     assert (b,x%16,m,target)==(46,14,58,57)
    else: assert turns.pop((b,i,x%16))==(m,target)
    assert names[target%12] in tones.split() and next_x-x<=4
    msg+=' resolves to '+names[target%12]+str(target//12-1)
   if i in (0,1,8):
    msg+=f' | paired oscillator {cents+1200*np.log2(1+.007/(2*np.pi)):+.4f} cents' 
   print(msg)
assert not turns
print(count,'onsets,',pitched,'pitched. Max nominal error',maximum,'cents')
print('Steady vibrato depth (cents), reed / bow:',*[round(1200*np.log2(1+d*r/(2*np.pi)),2) for d,r in [(.00068,31),(.00155,35)]])
print('All 18 non-chord tones and the doubled Bb resolved. No simultaneous minor seconds or minor ninths on the score grid.')
