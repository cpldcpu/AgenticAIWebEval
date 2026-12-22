"""The Sounding. One row every seven PAL fields. Period, volume and sample offsets."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw
root=Path(__file__).parent
out=open(root/'src/assets.h','w')
def array(name,data,typ='u16'):
    print('static const '+typ+' '+name+'[] = {',file=out)
    for i in range(0,len(data),24):print(','.join(map(str,data[i:i+24]))+',',file=out)
    print('};',file=out)
def title(lines):
    im=Image.new('1',(640,208))
    d=ImageDraw.Draw(im)
    for text,y,size,spacing,font in lines:
        f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',size)
        widths=[f.getlength(ch)+spacing for ch in text]
        x=(640-sum(widths)+spacing)/2
        for w,ch in zip(widths,text):
            d.text((x,y),ch,font=f,anchor='lm',fill=1)
            x+=w
    for y in [10,198]:
        d.line((210,y,302,y),1,2)
        d.line((338,y,430,y),1,2)
        d.polygon([(313,y),(320,y-6),(327,y),(320,y+6)],1)
    return im.resize((640,104)).tobytes()
cards=[
[('LATENT',92,104,17,'BASKVILL'),('P R E S E N T S',164,18,4,'consolab')],
[('ABYSS',85,124,20,'BASKVILL'),('A   S O U N D I N G',166,19,4,'consolab')],
[('ABYSS',62,62,12,'BASKVILL'),('GPT-6.3 ASTRA   /   CODEX',120,25,4,'consolab'),('MUSIC   +   CODE   +   DESIGN',158,17,3,'consolab')],
[('GREETINGS',56,48,9,'BASKVILL'),('OPUS   /   BLUEBERRY   /   ABYSS',109,22,2,'consolab'),('AND ALL WHO STILL LISTEN',154,21,3,'consolab')]]
array('titles',list(b''.join(map(title,cards))),'u8')
array('sine',np.rint(np.sin(np.arange(256)*np.pi/128)*127).astype(int),'s8')
samples=[]
def voice(v):
    start=len(samples)
    samples.extend(np.rint(v*120/max(abs(v))).astype(int))
    return start,len(v)//2
def wave(n,partials):
    x=2*np.pi*np.arange(n)/n
    return voice(sum(amp*np.sin(k*x) for k,amp in partials))
major=wave(1024,[(8,1),(10,.65),(12,.85),(15,.4),(24,.2),(31,.09)])
minor=wave(1024,[(10,1),(12,.73),(15,.89),(18,.45),(30,.24),(41,.07)])
bass=wave(128,[(1,1),(2,.38),(3,.22),(4,.15),(7,.08)])
bell=wave(16,[(1,1),(2,.43),(3,.15),(5,.1),(7,.08)])
flute=wave(16,[(1,1),(2,.15),(4,.04)])
rng=np.random.default_rng(42)
def drum(n,kind):
    t=np.arange(n)/11084
    v=rng.normal(size=n)
    if kind==0:v=np.sin(2*np.pi*(51*t-3*np.exp(-56*t)))*np.exp(-15*t)+.18*v*np.exp(-180*t)
    if kind==1:v=(.5*v+np.sin(2*np.pi*182*t)*np.exp(-45*t))*np.exp(-24*t)
    if kind==2:v=np.diff(v,prepend=0)*np.exp(-60*t)
    v[-4:]=0
    return voice(v)
kick,snare,hat=drum(2976,0),drum(2080,1),drum(896,2)
array('samples',samples,'s8')
def period(midi,length):
    return round(3546895/(440*2**((midi-69)/12)*length))
song=[]
chords=[[50,46,41,48],[50,46,53,48],[43,46,50,48],[50,53,46,48],[46,48,45,50],[43,50,46,45],[50,46,41,48],[46,48,50,53],[46,48,50,50]]
melodies=[[74,81,76,77],[81,84,79,77],[77,74,72,69],[74,76,81,84],[86,81,77,76],[74,69,72,76],[77,81,86,88],[89,88,84,81],[74,81,76,74]]
for bar in range(72):
    part=bar//8
    rootnote=chords[part][bar%4]
    m=rootnote in (50,43,45)
    chord=minor if m else major
    intervals=[0,7,3 if m else 4,12,14,7,12,7]
    for r in range(16):
        def event(inst,per,vol,trigger):
            assert 124<=per<1100,(inst,per)
            song.extend([inst[0],inst[1],per,vol+(256 if trigger else 0)])
        busy=part in [2,3,5,7]
        event(chord,period(rootnote,1024/(10 if m else 8)),3*[9,22,32,36,37,37,36,34,32,30,29,28,26,24,20,13][r]//2,r==0)
        step=2 if busy else 4
        note=rootnote-12+([0,0,12,0,0,7,0,12][r//2] if busy else 0)
        event(bass,period(note,128),([36,24] if busy else [34,30,25,18])[r%step] if bar>=4 and bar<69 else 0,r%step==0)
        if busy and bar%4>=2:
            note=rootnote+12+intervals[r//2]
            event(bell,period(note,16),28 if r%2==0 else 13,r%2==0)
        else:
            note=melodies[part][(bar%2)*2+r//8]
            if bar%4>=2 and note<=81:note+=12
            event(flute if part in (4,6,8) else bell,period(note,16),[33,29,23,17,13,9,6,4][r%8],r%8==0)
        pat='K.H.S.H.K.K.S.HH' if busy else 'K...H...S.....H.'
        if bar%8==7 and busy:pat='K.H.S.H.K.K.SSSS'
        if bar<6 or bar>=68 or part==4 and bar<36:pat='................'
        c=pat[r]
        event(dict(K=kick,S=snare,H=hat).get(c,kick),320,dict(K=62,S=52,H=28).get(c,0),c!='.')
array('score',song)

