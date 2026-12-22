"""Compile the non-mapper scenes and the Paula soundtrack after gen.py."""
import numpy as np, struct, sys, json, colorsys
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'tools'))
from lzmain import encode
out=open(root/'src/show.h','w')
disk=json.loads((root/'disk.json').read_text())
turns={f['name']:f for f in disk['files'] if f['name'].startswith('turn')}
files={}
def table(name,a,typ='u16'):
    print('static const '+typ+' '+name+'[]={'+','.join(map(str,np.asarray(a).flatten()))+'};',file=out)
def asset(name,a,n):
    b=b''.join(np.packbits((a>>i)&1).tobytes() for i in range(n))
    path='data/'+name+'.bin'
    packed=struct.pack('>I',len(b))+encode(b)
    print(name,len(b),len(packed))
    assert len(packed)<=122880
    (root/path).write_bytes(packed)
    files[name]=dict(name=name,path=path,pack=False,decoded=len(b))
def ink(h,s,v):
    return sum(round(c*15)<<i for i,c in zip([8,4,0],colorsys.hsv_to_rgb(h%1,s,v)))
def label(txt,size,w,h):
    font=ImageFont.truetype('C:/Windows/Fonts/arialbi.ttf',size)
    im=Image.new('L',(1200,240))
    ImageDraw.Draw(im).text((20,0),txt,255,font=font)
    return np.array(im.crop(im.getbbox()).resize((w,h)))>118
table('wave',np.rint(127*np.sin(np.arange(256)*np.pi/128)).astype(int),'s8')
a=np.zeros((88,336),int)
a[10:74,24:312]=label('LATENT',140,288,64)
y,x=np.indices(a.shape)
a*=np.interp(y,[10,26,38,39,45,68,74],[5,11,15,2,4,12,7]).astype(int)
a[(a>0)&(np.roll(a,2,0)==0)]=15
a[(a>0)&(np.roll(a,-2,1)==0)]=5
a[(a==0)&(np.roll(a,3,0)>0)]=2
asset('mark',a,4)
table('metal',[0x001,0x114,0x215,0x418,0x62a,0xa3a,0xe68,0xfa7,0xffa,0x168,0x189,0x3bd,0x6df,0xaff,0xdff,0xfff])
# Two independently lit helical bands and a ribbed core.
y,x=np.indices((512,336))
theta=y*np.pi/256
u=x-168-28*np.sin(theta*3)
a=np.zeros_like(x)
depth=a-500.
for j in range(3):
    t=theta+2*np.pi*j/3
    d=(u-71*np.cos(t))/(21+16*abs(np.cos(t*2)))
    z=72*np.sin(t)+d*18*np.cos(t*2)
    hit=(abs(d)<1)&(z>depth)
    val=3+3*np.cos(np.pi*d*1.5+t*2)+7*np.exp(-((d+.4*np.sin(t*3))*9)**2)+2*np.sin(t)
    val=np.where(abs(d)>.86,9,np.where((abs(d)>.7)&(abs(d)<.8),0,val))
    a[hit]=1+(j*10)+np.clip(val[hit],0,9).astype(int)
    depth[hit]=z[hit]
asset('helix',a,5)
table('alloy',[0x001]+[ink(h,1-(k/9)**2,.18+.82*(k/9)**.75) for h in (.53,.94,.096) for k in range(10)]+[0xfff])
y,x=np.indices((400,480))
r=np.hypot(y-200,x-240)
a=(r/5.6).astype(int)%4
b=((r+7*np.sin(np.arctan2(y-200,x-240)*6+r/24))/6).astype(int)%4
asset('rings',(a&1)+2*(b&1)+4*(a>>1)+8*(b>>1),4)
table('spectrum',[ink(k/64,.77-.22*np.cos(k*np.pi/8),.54+.46*np.cos(k*np.pi/8)) for k in range(64)])
im=Image.open(root/'art/prism.png').convert('RGB').resize((320,208),Image.Resampling.LANCZOS)
im=im.quantize(32,method=Image.Quantize.MEDIANCUT)
im=im.remap_palette(list(reversed(range(32))))
im.save(root/'art/indexed.png')
asset('title',np.asarray(im),5)
table('painting',[sum(round(c/17)<<j for c,j in zip(rgb,[8,4,0])) for rgb in np.array(im.getpalette()).reshape(-1,3)[:32]])
# Twin vanishing-point grids. A bank of palette registers acts as the z counter.
y,x=np.indices((144,480))
v=(y+10)/154
u=(x-240)/(v*64)
z=4/v
a=(np.floor(z*8).astype(int)%16)+16*(np.floor(u).astype(int)%2)
asset('road',a,5)
table('asphalt',[ink(h,.84-.6*(k==0),1 if k==0 else .19+.40*(k<8)+.09*(k==1)) for h in (.54,.91) for k in range(16)])
y,x=np.indices((112,320))
a=1+y//11
a[np.random.default_rng(42).random(a.shape)<.004]=15
a[((x-160)**2+(y-78)**2<45**2)&((y<66)|(y%7>1))]=13+(y[((x-160)**2+(y-78)**2<45**2)&((y<66)|(y%7>1))]<55)
a[y>105-abs(x-160)*(.18+.09*np.cos(x/13)) +5*np.sin(x/6)]=12
asset('sky',a,4)
table('sunset',[0x001,0x113,0x214,0x315,0x415,0x616,0x826,0xa26,0xc36,0xe46,0xf66,0xfa7,0x102,0xf97,0xffa,0xaff])
a=np.zeros((1024,320),int)
for i,s in enumerate(['PRISM','A LATENT TRACKMO','CODE + MUSIC','GPT-6.3 ASTRA','IN CODEX','TITLE ART','OPENAI IMAGEGEN','GREETINGS','TRIBAR   ABYSS   OFFSET','AND THE A500 SCENE','KEEP THE BEAM','RACING']):
    w=min(288,len(s)*15)
    a[116+i*80:144+i*80,160-w//2:160-w//2+w]=label(s,54,w,28)
asset('roll',a,1)
disk['files']=[(files|turns)[n] for n in 'mark helix rings turn2 title turn3 turn0 turn1 road sky roll'.split()]
(root/'disk.json').write_text(json.dumps(disk,indent=2))
table('lengths',[i['decoded'] for i in disk['files']],'u32')
exec((root/'song.py').read_text())


