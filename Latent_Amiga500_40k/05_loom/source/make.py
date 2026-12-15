"""Build the material atlas, shuttle paths, wordmarks and Paula ROM."""
from pathlib import Path
import math, numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent
out=open(root/'src'/'rom.h','w')
def table(name,a,kind='u8'):
    a=np.asarray(a).flatten()
    print('static const',kind,name+'[]={',file=out)
    for i in range(0,len(a),32): print(','.join(map(str,a[i:i+32]))+',',file=out)
    print('};',file=out)
pi=np.pi
sin,cos=np.sin,np.cos
y,x=np.mgrid[0:128,0:512]
a=y*pi/64
def relief(v,mask):
    return np.where(mask,1+(v>.45).astype(int)+(v>.81).astype(int),0)
# Four rails. Sort by depth, keeping the winning surface's priority bit.
tex=np.zeros_like(x)
depth=np.full(x.shape,-3.)
for k in range(4):
    u=(y%64)*pi/128+k*pi/2
    z=cos(u)
    d=x-256-108*sin(u)
    w=1+abs(z)*(21+6*z)
    value=.47-.42*d/w+.18*z+.22*cos(5*d/w+2)
    strip=relief(value,abs(d)<w)
    visible=(strip>0)&(z>depth)
    tex[visible]=strip[visible]
    depth[visible]=z[visible]
banks=[tex]
rear=(tex>0)&(depth<0)
# Bank 1: the wires pass behind the feed, the wide bands in front.
d=(x-np.round(10*sin(a*2)+3*sin(a*4),6)+12)%64
v=.5+.4*cos(d*.19-1.6)+.19*cos(a*2+d*.09)
wire=abs(d-47)<2
bands=relief(v,(d<32)|wire)
bands[(d>3)&(d<30)&(d%5<1)]=1
banks.append(bands)
# Two 64-byte rows share the atlas stride. The 64-row cycle must be exact.
for layer in (wire,rear):
    assert np.array_equal(layer[:64],layer[64:])
table('crossings',np.packbits(np.hstack([wire[:64],rear[:64]]),axis=1))
# Bank 2: two punched wheels cut from the same billet.
xx=(x%128)-64; yy=y-64
r=np.hypot(xx,yy); ang=np.arctan2(yy,xx)
gear=relief(.52-.43*cos(ang-.65)+.16*sin(r*.57),
 ((r<51+7*(cos(16*ang)>.05))&(r>38))|((r<42)&(cos(6*ang)>.48))|((r<17)&(r>7)))
gear[(r<8)|((r>18)&(r<37)&(cos(6*ang)<.48))]=0
gear[(abs(r-13)<1)|(abs(r-42)<1)]=3
gear[(r>44)&(r<48)&(cos(12*ang)>.94)]=0
banks.append(gear)
# Bank 3: long cut facets on a twisting foil ribbon.
u=abs(x-256)
p=(u+19*sin(a*2)+68*cos(a))%111
v=.53+.48*cos(.054*p+a*2)
foil=relief(v,(p<74)&(u<232))
foil[(p<75)&(p%8<1.6)]=1
foil[(p>80)&(p<83)]=3
banks.append(foil)
tiles=np.vstack(banks)
table('atlas',np.concatenate([np.packbits((tiles>>i)&1,axis=1) for i in [0,1]],axis=1))
t=np.arange(256)*pi/128
table('sine',np.rint(127*sin(t)).astype(int),'s8')
paths=[]
def path(h,v):
    off=np.clip(np.rint(h+88),0,175).astype(int)
    row=np.rint(v).astype(int)%128
    paths.extend(np.stack([row*128+(off//16)*2,15-off%16],axis=1).flatten())
path(0*t,np.arange(256))
path(79*sin(t),np.arange(256))
path(71*cos(t),61*sin(t))
path(80*sin(t),np.arange(256)+15*sin(3*t))
path(78*sin(t*2),0*t)
path((t/pi-1)*86,np.arange(256))
path(55*cos(t)+24*sin(4*t),64-63*cos(2*t))
path(0*t,np.abs(np.arange(256)-128))
table('paths',paths,'u16')
def textmark(msg,w,h,sz,font='arialbd',tracking=2):
    im=Image.new('1',(w,h))
    f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',sz)
    d=ImageDraw.Draw(im)
    x0=(w-sum(f.getlength(ch) for ch in msg)-(len(msg)-1)*tracking)/2
    for ch in msg:
        d.text((round(x0),h//2),ch,1,font=f,anchor='lm')
        x0+=f.getlength(ch)+tracking
    return im
(root/'src'/'mark.bin').write_bytes(textmark('L A T E N T    /    L O O M',320,16,11).tobytes())
# Square-cut stencil letters. Each O is a continuous racetrack.
logo=Image.new('1',(336,96))
d=ImageDraw.Draw(logo)
d.polygon([(23,20),(37,20),(37,62),(74,62),(74,76),(23,76)],1)
for x0 in [80,146]:
    d.rounded_rectangle((x0,20,x0+59,76),14,1)
    d.rounded_rectangle((x0+15,34,x0+44,62),5,0)
d.polygon([(212,76),(212,20),(231,20),(251,50),(271,20),(290,20),(290,76),(274,76),(274,41),(251,74),(228,41),(228,76)],1)
for j in range(3):d.rectangle((297+j*7,20,299+j*7,76),1)
logo.paste(textmark('L A T E N T     /     0 5',336,16,10),(0,0))
logo.paste(textmark('W A R P     +     W E F T',336,16,10),(0,80))



# Engraved escapement. The same millimetre scales surround the projected beads.
def dial():
    im=Image.new('1',(336,224))
    d=ImageDraw.Draw(im)
    for i in range(120):
        a=i*pi/60
        d.line([(168+r*cos(a),112+r*sin(a)) for r in (97,108 if i%5==0 else 101)],1,2 if i%5==0 else 1)
    for r in (74,76,87,94,113,139,145):
        d.ellipse((168-r,112-r,168+r,112+r),outline=1)
    for i in range(8):
        a=pi*(i+.5)/4
        x,y=168+90*cos(a),112+90*sin(a)
        d.ellipse((x-2,y-2,x+2,y+2),1)
    for i in range(18):
        x=24+i*6
        for sign in (-1,1):
            d.line((x,112+sign*74,x,112+sign*(80 if i%4==0 else 77)),1)
            d.line((336-x,112+sign*74,336-x,112+sign*(80 if i%4==0 else 77)),1)
    for x in (22,314):
        for y in range(22,210,6):
            d.line((x-2,y,x+2,y),1)
    # Rails on each side carry the four hardware-sprite shuttles.
    for side in (-1,1):
        for h in (118,137,156):
            x=168+side*h
            d.line((x,41,x,183),1)
        for y in range(48,180,4):
            for h in (126,149):
                x=168+side*h
                d.line((x,y,x+side*(4 if y%16 else 7),y),1)
        for yy in (33,191):
            cx=168+side*137
            d.rectangle((cx-19,yy-5,cx+19,yy+5),1)
            for x in range(cx-15,cx+15,6):d.line((x,yy+4,x+4,yy-4),0,3)
        for h in (110,116,122,128,134,140,146,152):
            x=168+side*h
            d.line((x,12,x,18),1)
            d.line((x,206,x,212),1)
    return im
# Two-bit, 16 by 17 piston heads. Header and terminator are added in RAM.
head=Image.new('L',(16,17))
hd=ImageDraw.Draw(head)
hd.polygon([(0,2),(15,2),(15,10),(8,16),(0,10)],1)
hd.rectangle((1,3,14,9),2)
hd.line((3,4,12,4),3)
for j in range(3,14,3):hd.line((j,6,j-2,9),1)
hd.line((7,11,8,13),3)
packed=np.stack([np.packbits((np.array(head)>>k)&1,axis=1) for k in range(2)],axis=1)
table('piston',packed)
table('engraving',np.frombuffer(dial().tobytes(),dtype=np.uint8))
# Hollow rings, a stud with a specular notch and a slotted shuttle.
sprites=[]
for kind in range(3):
    for radius in (3,5,6,7):
        img=Image.new('1',(32,16))
        d=ImageDraw.Draw(img)
        r=radius
        if kind==2:
            d.polygon([(8,8-r),(8+r,8),(8,8+r),(8-r,8)],1)
            d.line((8-r+2,8,8+r-2,8),0)
        else:
            d.ellipse((8-r,8-r,8+r,8+r),1)
            if kind==0:d.ellipse((10-r,10-r,6+r,6+r),0)
            else:d.arc((9-r,9-r,7+r,7+r),20,145,0,2)
        sprites.extend(img.tobytes())
table('stamps',sprites)
# Orthographic point sets, in draw order along the moving thread.
forms=[]
for k in range(4):
    u=np.arange(48)*pi/24
    if k==0:X,Y,Z=92*cos(u),65*sin(u),26*sin(6*u)
    if k==1:X,Y,Z=29*(sin(u)+2*sin(2*u)),27*(cos(u)-2*cos(2*u)),56*sin(3*u)
    if k==2:X,Y,Z=95*cos(3*u),56*sin(2*u),52*sin(5*u)
    if k==3:X,Y,Z=86*cos(u),61*sin(u*4),64*sin(u)
    forms.extend(np.stack([X,Y,Z],axis=1).round().astype(int).flatten())
table('forms',forms,'s16')
# 90 degrees of a 16-tooth gear, borne on a 4-spoke hub.
gears=[]
yy,xx=np.mgrid[:64,:64]-.0
xx-=31.5; yy-=31.5
rr=np.hypot(xx,yy)
for j in range(16):
    theta=np.arctan2(yy,xx)+j*pi/32
    image=((rr<27+4*(cos(16*theta)>.05))&(rr>21))|((rr<23)&(cos(theta*4)>.58))|((rr<=10)&(rr>5))
    image[(rr<4)|(abs(rr-24)<.65)]=False
    gears.extend(np.packbits(image))
table('wheel',gears)
# A quarter of a fluted bore. Store phase, not colour. Opposite
# quadrants share a plate and the colour wheel runs in either direction.
yy,xx=np.mgrid[:112,:160]
r=np.hypot(xx+.5,yy+.5)
a=np.arctan2(yy+.5,xx+.5)
radius=r*(1+.085*cos(a*8))
val=120/(1+radius/22)+1.85*cos(a*12)+.52*cos(a*48)
phase=1+np.floor(val).astype(int)%15
phase[(radius<9)|(cos(a*24)>.975)]=0
table('bore',np.concatenate([np.packbits((phase>>b)&1) for b in range(4)]))
table('reverse',[int(f'{i:08b}'[::-1],2) for i in range(256)])
# Engraved legend on the reversing side of the nameplate.
def binding(im):
    d=ImageDraw.Draw(im)
    for k in range(2):
        j=18 if not k else 204
        for x in range(27,311,5):
            n=5 if (x-27)%25==0 else 2
            d.line((x,j,x,j+n*(1 if k==0 else -1)),1)
        for x in [18,317]:
            d.ellipse((x-3,j-3,x+3,j+3),outline=1)
            d.point((x,j),1)
    for side in (-1,1):
        for j in range(6):
            x=168+side*(45+7*j)
            for y in (37,189): d.line((x,y,x+side*4,y-5),1,2)
    return im
intro=Image.new('1',(336,224))
intro.paste(logo,(0,64))
table('face',np.frombuffer(binding(intro).tobytes(),dtype=np.uint8))
end=Image.new('1',(336,224))
for line,y,size,spacing in [('LATENT    05',44,11,3),('CODEX',67,43,4),('C O D E    +    S O U N D',119,10,1),('DIRECTED BY AZURE',144,10,2),('AMIGA 500    /    40K',165,9,1)]:
    end.paste(textmark(line,336,size+6,size,tracking=spacing),(0,y))
table('reverseFace',np.frombuffer(binding(end).tobytes(),dtype=np.uint8))
# Forty-eight beads return to a single word. Each letter gets exactly
# twelve nodes, including the hinge points of the central V.
dots=[]
dots.extend([(-115,y,0) for y in range(-23,24,7)])
dots.extend([(x,23,0) for x in range(-108,-74,7)])
for center in (-38,19):
    for j in range(12):
        a=j*pi/6
        dots.append((round(center+19*cos(a)),round(24*sin(a)),0))
for x in (58,106):
    dots.extend([(x,y,0) for y in (-22,-7,8,23)])
dots.extend([(68,-14,0),(77,-4,0),(87,-4,0),(96,-14,0)])
assert len(dots)==48
# The last four points mark the inner edges of the M.
table('signature',dots,'s16')


