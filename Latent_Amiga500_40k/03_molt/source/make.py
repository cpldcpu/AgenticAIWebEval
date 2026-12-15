"""Print plates, scroll fields and instruments for Molt."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from math import *
import random
folder=Path(__file__).parent
out=open(folder/'src'/'data.h','w')
def array(name,a,typ='u8'):
    a=np.asarray(a).flatten()
    print('static const',typ,name+'[] = {',file=out)
    for i in range(0,len(a),32): print(','.join(map(str,a[i:i+32]))+',',file=out)
    print('};',file=out)
def start():
    global im,d
    im=Image.new('L',(320,208))
    d=ImageDraw.Draw(im)
def oval(x,y,w,h,c=2,b=None):
    d.ellipse((x-w,y-h,x+w,y+h),c,b)
def line(p,c=3,w=1):
    d.line(p,c,w)
def curve(p,c=3,w=1):
    pts=[]
    for i in range(61):
        a=np.array(p,float)
        while len(a)>1:a=a[:-1]+(a[1:]-a[:-1])*i/60
        pts.append(tuple(a[0].round()))
    line(pts,c,w)
    return pts
def label(y,s,size,spacing=2,font='arialbd'):
    f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',size)
    x=160-(sum(f.getlength(ch) for ch in s)+spacing*(len(s)-1))/2
    for ch in s:
        d.text((round(x),y),ch,3,f,anchor='lm')
        x+=f.getlength(ch)+spacing
def star(x,y,r):
    d.polygon([(x,y-r),(x+1,y-1),(x+r*.7,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r*.7,y),(x-1,y-1)],3)
def shrine():
    for r in [80,83,98]:
        d.arc((160-r,104-r,159+r,103+r),192,348,2)
        d.arc((160-r,104-r,159+r,103+r),12,168,2)
    for i in range(60):
        a=i*pi/30
        line([(160+r*cos(a),104+r*sin(a)) for r in [86,94 if i%5==0 else 89]],3)
    for x in [46,274]:
        star(x,104,10)
        for y in [84,124]:oval(x,y,1,1,3)
plates=[]
def save(mirror=True):
    a=np.array(im)
    if mirror:a[:,160:]=a[:,:160][:,::-1]
    plates.append(a)
    for b in range(2):
        array('p%d_%d'%(len(plates)-1,b),np.packbits((a[:,:160 if mirror else 320]>>b)&1))
start()
shrine()
d.rectangle((0,60,319,145),0)
label(103,'MOLT',78,-3,'georgiab')
label(40,'L A T E N T',11,1)
label(163,'A M I G A   /   0 3',10,1)
save(False)
start()
shrine()
# An egg in a calyx
for j in range(5):
    x=99+j*9
    p=curve([(160,171),(x,150),(x,100+j*6)],2)
    q=curve([(x,100+j*6),(x+34,114),(160,171)],3)
    d.polygon(p+q,1,2)
    for k in range(6,56,5):line([p[k],q[60-k]],2)
oval(160,94,34,48,1,3)
for j in range(-9,10):
    y=94+j*5
    width=34*sqrt(1-(j*5/48)**2)
    curve([(160-width,y),(160,y+9),(160+width,y)],2)
for i in range(9):d.arc((126+i*4,46,194-i*4,142),100,260,2)
oval(160,94,18,24,1,3)
oval(160,94,11,15,2)
star(160,94,12)
save()
start()
# swallowtail caterpillar on a thorn branch
rng=random.Random(23)
for i in range(13):
    x=12+i*25;y=176-i*4
    p=curve([(x,y),(x-36,y-14),(x-26,y-52)],2)
    q=curve([(x-26,y-52),(x+12,y-27),(x,y)],2)
    d.polygon(p+q,1,2)
    for k in range(6,60,5):line([p[k],q[60-k]],2)
line([(0,181),(320,129)],1,10)
line([(0,176),(320,124)],3,2)
for i in range(15):
    x=57+i*14;y=146-i*2-48*exp(-((i-7)/3)**2)-53*exp(-((i-14)/1.7)**2)
    r=12+min(i,6)
    for j in range(7):
        a=rng.uniform(-2.8,-.4)
        line([(x,y),(x+cos(a)*30,y+sin(a)*30)],3)
    curve([(x,y+8),(x-12,y+27),(x+5,min(y+29,174-x*.16))],1,5)
    oval(x,y,r-3,r,1,3)
    d.arc((x-r+1,y-r+3,x+r-4,y+r),120,260,2,4)
    oval(x-6,y-5,5,6,2)
    oval(x-6,y-5,2,3,3)
    oval(x-6,y+7,2,2,3)
curve([(248,60),(253,15),(295,31)],3,2)
curve([(243,60),(231,22),(267,14)],2,2)
oval(257,67,13,16,2,3)
oval(260,64,7,7,1,3)
oval(262,62,2,2,3)
save(False)
start()
shrine()
for x in [155,158,159]:line([(x,0),(159,35)],3)
p=[(160,28),(151,40),(147,61),(131,94),(126,128),(136,163),(150,179),(160,184)]
d.polygon(p,1,3)
for j in range(12):
    x=156-min(j*2.9,24)
    curve([(x,44+j*8),(x-11,93+j*4),(159,108+j*6)],2,2)
for j in range(7):
    curve([(130+j,112),(134+j*3,158),(159,183-j*3)],3 if j%3==0 else 2)
for j in range(6):oval(146-j*2,76+j*10,2,3,3)
save()
start()
shrine()
d.rectangle((0,68,319,140),0)
label(82,'CODE   ART   SOUND',10,3)
label(108,'CODEX',36,4,'georgiab')
label(134,'L A T E N T',11)
save(False)
start()
# Hindwing streamers, scalloped margins and eyespots
for j in range(12):
    curve([(156,92),(47+j*3,129),(108,142),(67+j,194-j*2)],2 if j%3 else 3,2)
for j in range(15):
    a=pi*(.48+j*.046)
    x=146+cos(a)*81;y=93+sin(a)*73
    oval(x,y,12,10,1,3)
    oval(x,y,7,6,2)
    oval(x,y,4,3,3)
oval(113,116,43,44,2,1)
for j in range(17):
    a=pi*(.42+j*.043)
    line([(155,94),(116+cos(a)*40,115+sin(a)*43)],1,2)
for x,y,r in [(111,134,18),(75,76,23)]:
    if x==75:
        p=curve([(157,97),(104,31),(47,24),(12,17)])
        q=curve([(12,17),(17,92),(56,141),(157,107)])
        d.polygon(p+q,2,3)
        for i in range(1,48,2):
            line([q[i],(152,101)],1)
            oval(*q[i],4,4,1,3)
        for i in range(4,55,3):
            x1,y1=p[60-i]
            line([(x1,y1),(151,101)],1)
        for j in range(3):
            curve([(18+j*6,28+j*5),(42+j*7,96),(76,120-j*5),(143,107)],3,2)
        for i in range(4,47,3):
            u,v=q[i]
            oval(.88*u+18,.88*v+12,3,3,1,3)
    for size,c in [(r,1),(r-3,3),(r-5,2),(r-8,1),(r-11,2)]:
        oval(x,y,size,size,c)
    star(x,y,r-11)
for j in range(9):
    oval(159,144-6*j,4+j*.55,6,1,2)
oval(159,94,10,18,1,3)
for j in range(5):line([(151+j,85),(157,109-j)],2)
curve([(157,84),(143,31),(105,30)],3)
for i in range(14):
    curve([(156-i*1.6,76-i*3),(143-i*2,72-i*3),(141-i*2,65-i*3)],2)
oval(156,79,4,5,3)
base=im
# Project a pair of articulated wings, preserving a rigid central body.
# The sweep raises the hindwing as the tips turn toward the viewer.
for angle in (0,25,46,63,79):
    start()
    src=np.array(base)
    y,x=np.mgrid[:208,:160]
    a=radians(angle)
    radius=np.maximum(0,150-x)
    u=radius/(cos(a)+radius*sin(a)/520)
    depth=u*sin(a)
    sy=99+(y-99)*(1+depth/1250)-depth*.04+depth*.03*np.cos((y-28)*.023)
    sx=np.where(x<150,150-u,x)
    mask=(sx>=0)&(sy>=0)&(sy<207.5)
    half=np.zeros_like(sx,dtype=np.uint8)
    half[mask]=src[sy[mask].round().astype(int),sx[mask].round().astype(int)]
    im.paste(Image.fromarray(half),(0,0))
    save()
# Eye socket, then a separate scrollable iris on the even planes
start()
for i in range(38):
    a=pi*(.5+i/37)
    r=96+10*sin(7*a)
    line([(160+1.48*k*cos(a),104+k*sin(a)) for k in (64,r)],2,1+i%3)
    if i%4==0:oval(160+1.48*r*cos(a),104+r*sin(a),3,3,3)
for j in range(5):
    curve([(18,104),(160,-43+j*14),(302,104)],1,7)
    curve([(18,104),(160,-43+j*14),(302,104)],2,2)
    curve([(18,104),(160,251-j*14),(302,104)],1,7)
    curve([(18,104),(160,251-j*14),(302,104)],2,2)
p=curve([(24,104),(160,-10),(296,104)])
q=curve([(296,104),(160,218),(24,104)])
d.polygon(p+q,3,1)
for i in range(4,26):
    x,y=p[i]
    line([(x,y),(x+18-i*.5,104)],2)
    line([(x,208-y),(x+18-i*.5,104)],2)
save()
start()
oval(160,104,57,57,1)
oval(160,104,51,51,2)
for i in range(100):
    a=i*tau/100
    line([(160+cos(a)*r,104+sin(a)*r) for r in (rng.randint(17,35),rng.randint(43,54))],1 if i%3 else 3,2)
oval(160,104,26,26,1,3)
star(160,104,15)
oval(142,84,7,7,3)
oval(160,95,3,3,3)
save()

# The lake. Sky is index 2 so the Copper can shade it without
# spilling colour into the border. Reflect the shore in the bitmap.
start()
d.rectangle((0,0,319,207),2)
for i in range(68):
    x=rng.randrange(160); y=rng.randrange(75)
    d.point((x,y),3)
    if i%16==0:star(x,y,3)
for radius in (58,61,72):
    d.arc((160-radius,86-radius,159+radius,85+radius),163,267,3)
oval(160,86,52,52,3)
for i in range(13):
    y=rng.randrange(46,114)
    x=rng.randrange(48,137)
    line([(x,y),(x+rng.randrange(8,41),y)],2)
for layer in range(2):
    for x in range(161):
        y=int(72+30*layer+x*.27+7*sin(x*.103+layer)+4*sin(.21*x)+rng.randrange(4))
        line([(x,y),(x,153)],1-layer)
for x in range(2,150,4):
    h=int((154-x)*rng.uniform(.09,.42))
    y=int(115+x*.26)
    line([(x,y-h),(x,y+8)],0)
    for k in range(1,h,2):
        w=int(k*.18*rng.uniform(.55,1.3))
        line([(x-w,y-h+k+2),(x,y-h+k),(x+w,y-h+k+2)],0,2)
line([(0,151),(159,151)],0,3)
for y in range(153,208):
    im.paste(im.crop((0,304-y,160,305-y)),(0,y))
    if y%3==0:
        x=rng.randrange(90,160)
        line([(x,y),(min(x+13,159),y)],1)
save()

print('static const u8 *const art[][2]={'+','.join('{p%d_0,p%d_1}'%(i,i) for i in range(len(plates)))+'};',file=out)
y,x=np.mgrid[-128:128,-128:128]
# Reflect a quadrant on both axes at startup.
x=x[:128,:128]+.5
y=y[:128,:128]+.5
r=np.hypot(x,y)
array('rings',np.packbits(np.sin(.48*r+2*np.sin(r*.11))>.60))
array('silk',np.packbits(np.cos(x*pi/8+3*np.cos(y*pi/64)+2*np.sin(x*pi/32))>.62))
# Four frames of a small companion species in two sizes.
flock=[]
for width in (4,8):
    for spread in (1,.72,.32,.72):
        rows=[]
        for j in range(12):
            k=min(11,j*8//width)
            # Cut air between the forewings. Keep a slim body and tails.
            edge=[8,8,8,7,7,6,5,6,6,5,4,4]
            gap=[7,5,3,2,1,1,0,1,2,3,3,3]
            scale=spread*width/8
            wing=(1<<ceil(edge[k]*scale))-(1<<int(gap[k]*scale))
            if 2<=k<=9:wing|=1
            rows.append((wing<<8)|int(f'{wing:08b}'[::-1],2))
        flock+=rows
array('flock',flock,'u16')
array('sn',np.rint(125*np.sin(np.arange(256)*pi/128)).astype(int),'s8')
array('rev',[int(f'{i:08b}'[::-1],2) for i in range(256)])

# Looping voices. The two chord tables span 4 or 10 cycles of the root.
for name,n,partials in [('bass',128,[1,.32,.19,.09]),('reed',24,[1,.1,.42,.15,.21]),('glass',24,[1,.54,.04,.18,.04,.1]),('minor',512,[0]*9+[1,0,.8,0,0,.6]),('major',256,[0,0,0,1,.8,.6])]:
    wave=sum(a*np.sin(np.arange(n)*tau*(j+1)/n) for j,a in enumerate(partials))
    array(name,np.rint(120*wave/max(abs(wave))).astype(int),'s8')
t=np.arange(2112)/9000
noise=np.random.default_rng(77).uniform(-1,1,len(t))
hat=np.diff(noise,prepend=0)*np.exp(-65*t)*.48
kick=np.sin(tau*(49*t+2.7*(1-np.exp(-65*t))))*np.exp(-15*t)
snare=(.62*noise+.38*np.sin(tau*184*t))*np.exp(-23*t)
for name,w in [('kick',kick+.33*hat),('snare',snare),('hat',hat[:620])]:
    array(name,np.rint(np.clip(w*31,-31,31)).astype(int)*4,'s8')
# 16ths, PAL speed 6. 0 means release by envelope.
events=[]
def play(inst,note,vol):
    cycles=[1,1,1,10,4][inst] if inst<5 else 1
    n=[128,24,24,512,256][inst] if inst<5 else 1
    period=round(3546895*cycles/(n*440*2**((note-69)/12))) if inst<5 else 394
    assert 124<=period<65536
    return [period,inst,vol]
for bar in range(32):
    section=bar//4
    root=[38,34,41,36,38,34,36,33][bar%8]
    if bar>=28:root=[34,36,38,38][bar-28]
    minor=root==38
    notes=[0,7,12,15 if minor else 16,19,24]
    for i in range(16):
        ch=[[0,0,0] for _ in range(4)]
        if i in ([0,6,10] if section in [0,3,7] else [0,3,6,8,11,14]):
            ch[0]=play(0,root+(12 if i in (3,11) else 7 if i==14 else 0),36)
        if section in (0,3,7):
            if i in (0,8):ch[1]=play(3 if minor else 4,root+12,36)
        elif i in ([0,6,10] if section<5 else [0,3,8,10]):
            ch[1]=play(5,0,62)
        elif i in (4,12) or (bar%4==3 and i in (13,15)):
            ch[1]=play(6,0,51)
        elif i%2==0 or section in (4,6):ch[1]=play(7,0,31 if i%2 else 46)
        if i%2==0 or section in (2,4,6):
            ix=[0,2,1,3,4,1,2,1,0,3,4,2,3,1,4,2][i]
            if section==4:ix=(ix+bar)%5
            ch[2]=play(2,root+24+notes[ix],31 if i%2==0 else 16)
        motif=[[69,72,74,77,76],[74,72,69,65,67],[69,72,77,81,79],[76,74,72,67,69]]
        if section in (1,2,5,6,7) and i in (0,5,8,11,14):
            ch[3]=play(1,motif[bar%4][[0,5,8,11,14].index(i)]-(12 if section in (1,7) else 0),33)
        if section==4 and i%4==0:ch[3]=play(3 if minor else 4,root+12,30)
        # Expose the melody in the cocoon. The eye answers with a
        # climbing snare roll, then a breath before the downbeat.
        if section==3:
            if bar<14:ch[0]=[0]*3
            if i in (0,6,12):
                ch[3]=play(2,[74,72,69,64][bar-12]+[0,7,12][i//6],34-i*2)
            if i%4:ch[2]=[0]*3
        if bar==19:
            if i>=6:ch[1]=play(6,0,min(60,13+(i-6)*6))
            if i>=12:ch=[[0,0,0] for _ in range(4)]
        if section in (5,6):
            # A broader line than the larva's five-note figure.
            tune=[[74,81,79,77],[76,77,74,72],[69,72,77,81],[79,76,72,69],
                  [81,84,86,81],[77,74,70,72],[76,79,84,79],[76,73,69,73]][bar-20]
            ch[3]=play(1,tune[[0,6,9,14].index(i)],41) if i in (0,6,9,14) else [0]*3
            if i in (0,8):ch[2]=play(3 if minor else 4,root+12,44)
            elif i in (1,2,3,9,10,11):ch[2]=[0]*3
            if bar==20 and i<8:
                ch[0]=play(0,38,53) if i==0 else [0]*3
                if i:ch[1]=[0]*3
            if bar==27 and i>=8:ch[1]=play(6,0,34+i) if i%2==0 else [0]*3
        if section==7:
            if i%4 or bar>29:ch[2]=[0]*3
            if bar>29:ch[0]=[0]*3
            if bar>=30:ch[3]=play(2,74 if bar==30 else 86,36) if not i else [0]*3
        if bar==31 and i>0:ch=[[0,0,0]]*4
        events.extend(ch)
array('score',events,'u16')



# The small loading inscription is embedded in the disk boot sector.
start()
label(10,'L A T E N T     /     0 3',11,1)
(folder/'src'/'mark.bin').write_bytes(np.packbits(np.array(im)[2:18]>0).tobytes())


