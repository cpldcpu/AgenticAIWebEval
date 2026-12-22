"""COLOURFAST data: pictures, sprites, textures, maps -> data/*.bin, src/tables.h.   --art converts the pictures again
(--art name,name only those). Needs numpy, scipy, numba, Pillow, opencv-python."""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ni
H=Path(__file__).resolve().parent; ART=H/'art/codex'; DATA=H/'data'; DATA.mkdir(exist_ok=True)
sys.path.insert(0,str(H.parents[1]/'tools'))
from lzmain import encode as lz
import ham, canyon as canyon_, solid
FONTS=Path('C:/Windows/Fonts')
def load(n,size=None):
    im=Image.open(ART/(n+'.png')).convert('RGB'); return im.resize(size,Image.LANCZOS) if size else im
def be(a): return np.asarray(a).astype('>u2').tobytes()
def rgb12(a): q=np.clip(np.floor(np.asarray(a,float)/17+.5),0,15).astype(int); return q[...,0]<<8|q[...,1]<<4|q[...,2]
def keyed(a): a=np.asarray(a).astype(int); return (a[...,0]>140)&(a[...,2]>140)&(a[...,1]<120)&(abs(a[...,0]-a[...,2])<100)
def keyed_strict(a): a=np.asarray(a).astype(int); return (a[...,0]>225)&(a[...,2]>225)&(a[...,1]<60)
def cut(im,size,key=keyed):
    """a picture on magenta -> resized colours without fringe, alpha 0..1"""
    a=np.asarray(im,float); k=ni.binary_dilation(key(a),iterations=1); i=ni.distance_transform_edt(k,return_distances=False,return_indices=True)
    f=a[i[0],i[1]]; c=Image.fromarray(f.astype(np.uint8)).resize(size,Image.LANCZOS); m=Image.fromarray((~k*255).astype(np.uint8)).resize(size,Image.LANCZOS)
    return np.asarray(c,float),np.asarray(m,float)/255
def vivid(a,s=1.1,g=1.0): a=np.asarray(a,float); l=a.mean(-1,keepdims=True); return np.clip(255*(np.clip(l+(a-l)*s,0,255)/255)**g,0,255)
def no_butterfly(im,area=(0,0,1,1)):
    """paint the blue butterfly out of a picture's sky"""
    import cv2
    a=np.asarray(im).copy(); h=cv2.cvtColor(a,cv2.COLOR_RGB2HSV); b=(h[...,0]>95)&(h[...,0]<118)&(h[...,1]>190)&(h[...,2]>120); H0,W0=b.shape; ar=np.zeros_like(b); ar[int(area[1]*H0):int(area[3]*H0),int(area[0]*W0):int(area[2]*W0)]=1; b&=ar
    lab,n=ni.label(ni.binary_dilation(b,iterations=6)); s=ni.sum(b,lab,range(1,n+1)); i=int(np.argmax(s))+1; print('butterfly at',ni.center_of_mass(lab==i),s.max())
    m=ni.binary_dilation(lab==i,iterations=20).astype(np.uint8); return Image.fromarray(cv2.inpaint(a,m,9,cv2.INPAINT_TELEA))
# ------------------------------------------------------------------ pictures
def pack(name,ops,extra): raw=ham.planar(ops)+extra; (DATA/f'{name}.bin').write_bytes(lz(raw)); return len(raw)
def order(o,p,regs):
    """the Copper has just enough time between two lines: registers used late on a line are set last"""
    out=[]
    for y in range(256):
        fu={r:(np.where(o[y]==r)[0][0] if (o[y]==r).any() else 400) for r in regs}; out+=[r<<12|int(p[y,r]) for r in sorted(regs,key=lambda r:fu[r])]
    return be(out)
def sham(name):
    im=load(name)
    if name in('title','trunk'): im=no_butterfly(im,(.6,0,.8,.15) if name=='trunk' else (0,0,1,1))
    a=np.asarray(im.resize((320,256),Image.LANCZOS),float)
    if name=='title':
        l=load('logo'); k=~keyed_strict(l); ys,xs=np.where(k); l=l.crop((xs.min()-2,ys.min()-2,xs.max()+3,ys.max()+3)); w=300; h=round(l.size[1]*w/l.size[0]*1.0); c,m=cut(l,(w,h),keyed_strict)
        x,y=10,8; m=m[...,None]; sh=np.zeros((256,320,1)); sh[y+4:y+4+h,x+4:x+4+w]=m; a*=1-.45*ni.gaussian_filter(sh,(3,3,0)); a[y:y+h,x:x+w]=a[y:y+h,x:x+w]*(1-m)+c*m
    a=vivid(a); o,p,s,e=ham.encode(a,dith=.45); Image.fromarray(s).save(H/f'art/{name}_ham.png'); print(name,'rms %.1f'%e)
    return pack(name,o,order(o,p,range(1,16)))
def smoothparts(m,small):
    """drop specks from a yes/no picture"""
    for v in (0,1):
        lab,n=ni.label(m==v); s=ni.sum(np.ones_like(m),lab,range(n+1)); m=np.where((m==v)&(s[lab]<small),1-v,m)
    return m
def held(name):
    """body pixels only ever modify green: red and blue of every region live in one colour register a line"""
    if name=='hero':
        im=load('hero'); im=im.crop((0,100,im.size[0],100+int(im.size[0]*.75))); c,m=cut(im,(320,240)); bg=np.asarray(load('forest',(320,256)),float)*.62; a=bg.copy(); y0=16
        m3=m[...,None]; a[y0:]=a[y0:]*(1-m3)+c*m3; al=np.zeros((256,320)); al[y0:]=m
        r,g,b=(a[...,i] for i in range(3)); body=(al>.6)&(g>r*1.04)&(g>b*1.15); fly=np.zeros((256,320),bool); fly[:73,281:]=1
        a[fly]=bg[fly]; body&=~fly
        body=smoothparts(body.astype(int),60)>0
        yy,xx=np.mgrid[:256,:320]; eye=((xx-268)/19.)**2+((yy-81)/15.)**2<1; body&=~eye | (g>r*1.25)
        body=smoothparts(body.astype(int),40)>0; n=10
    else:
        im=load('latent'); k=~keyed(im); ys,xs=np.where(k); im=im.crop((xs.min()-2,ys.min()-2,xs.max()+3,ys.max()+3)); w=308; h=180; c,m=cut(im,(w,h)); bg=np.zeros((256,320,3)); bg[:]=np.linspace(0,1,256)[:,None,None]**1.5*np.array([10,30,95])+[0,0,14]
        a=bg.copy(); y0,x0=36,6; m3=m[...,None]; a[y0:y0+h,x0:x0+w]=a[y0:y0+h,x0:x0+w]*(1-m3)+c*m3; al=np.zeros((256,320)); al[y0:y0+h,x0:x0+w]=m
        body=(al>.55)&(a[...,1]>38); body=smoothparts(body.astype(int),50)>0; n=12; yy,xx=np.mgrid[:256,:320]
    G=a[...,1]; lum=ni.gaussian_filter(np.where(body,G,0),2.2)/np.maximum(ni.gaussian_filter(body.astype(float),2.2),.05)
    th=np.median(lum[body])*.86; light=smoothparts(np.where(body,(lum>th).astype(int),1),70)
    # regions: light and dark bands, numbered along the body
    R=np.zeros((256,320),int); half=n//2; pos=np.clip((xx+(yy-128)*(.35 if name=='hero' else 0))/320,0,.999); q=(pos*half).astype(int)
    if name=='hero':                              # whole bands: the number comes from each band's centre
        for v in (0,1):
            lab,k=ni.label(body&(light==v)); cen=ni.mean(pos,lab,range(1,k+1)) if k else []
            for i in range(k): R[lab==i+1]=(1+v*half)+(int(cen[i]*half) if v==0 else 0)
            if v==1: f=body&(light==1); R[f]=1+half+q[f]
    else:                                         # letters: the dark outline keeps them apart
        lab,k=ni.label(ni.binary_opening(body,iterations=1)); sz=ni.sum(body,lab,range(1,k+1)); big=sorted(np.argsort(sz)[-6:]+1,key=lambda i:ni.center_of_mass(lab==i)[1]); print('letters',sorted(sz)[-8:])
        near=ni.distance_transform_edt(~np.isin(lab,big),return_distances=False,return_indices=True); L=np.zeros(k+1,int); L[big]=range(6); w_=L[lab[near[0],near[1]]]; R[body]=(1+light*half+w_)[body]
    al1=np.clip(G,0,255); a[...,1]=np.where(body,np.clip(255*(al1/235)**.82,0,255),a[...,1])
    T=ham.target(a,.5)[...,1]; ent=R*(R!=np.roll(R,1,1)); ent[:,0]=R[:,0]        # the green of the pixels where a line enters a region
    fixed=np.zeros((256,16,3)); fixed[:,1:n+1]=[2,3,2]
    for i in range(1,n+1):
        g=[T[y][ent[y]==i].mean() if (ent[y]==i).any() else 3 for y in range(256)]; fixed[:,i,1]=np.floor(np.array(g)+.5)
    o,p,s,e=ham.encode(vivid(a,1.05) if name=='hero' else a,R,slots=range(n+1,16),fixed=fixed,dith=.5); print(name,'free rms %.1f'%e,'regions',np.bincount(R.ravel())[1:])
    Image.fromarray(s).save(H/f'art/{name}_ham.png'); return pack(name,o,order(o,p,range(n+1,16))+be(fixed[:,1:n+1,1]*16))
FW,FH=48,80
def fly():
    im=load('fly'); a=np.asarray(im,float); k=~keyed(a); W=im.size[0]//4; cols=[np.where(k[:,i*W:(i+1)*W])for i in range(4)]
    y0=min(c[0].min() for c in cols); y1=max(c[0].max() for c in cols)+1; s=FH/(y1-y0); out=b''; fr=[]; ms=[]
    print('fly',W,y0,y1,[(c[1].min(),c[1].max()) for c in cols])
    for i in range(4):
        w=FW/s; cx=(cols[i][1].min()+cols[i][1].max())/2 if i!=3 else None
        # the body sits at the same place in every frame: align on the dark blob
        b=k[:,i*W:(i+1)*W]&(a[:,i*W:(i+1)*W].max(-1)<60); by,bx=np.where(b); lo=np.histogram(by,bins=40); 
        x0=i*W+(cols[i][1].min()+cols[i][1].max())/2-w/2
        box=(int(x0),y0,int(x0+w),y1); c,m=cut(im.crop(box),(FW,FH)); lab,nl=ni.label(m>.45); sz=ni.sum(m>.45,lab,range(nl+1)); fr.append(c); ms.append((m>.45)&(sz[lab]>25))
    allp=np.concatenate([c[m] for c,m in zip(fr,ms)])/17; rng=np.random.default_rng(3)
    P=allp[rng.choice(len(allp),15)]
    for _ in range(30):
        d=((allp[:,None]-P[None])**2).sum(2); q=d.argmin(1)
        for j in range(15): P[j]=allp[q==j].mean(0) if (q==j).any() else allp[d.min(1).argmax()]
    P=np.clip(np.round(P),0,15); prev=np.zeros((FH,FW*4,3),np.uint8)+90
    for n in range(4):
        ix=((fr[n][:,:,None]/17-P[None,None])**2).sum(3).argmin(2)+1; ix[~ms[n]]=0; t=prev[:,n*FW:(n+1)*FW]; t[ms[n]]=(P[ix-1]*17)[ms[n]]
        for c in range(FW//16):
            pl=[np.packbits((ix[:,c*16:c*16+16]>>p)&1,axis=1) for p in range(4)]
            for u,v in ((0,1),(2,3)): out+=b'\0'*4+np.concatenate([pl[u],pl[v]],1).tobytes()+b'\0'*4
    (DATA/'fly.bin').write_bytes(out); Image.fromarray(prev).resize((FW*12,FH*3),0).save(H/'art/fly_ocs.png'); return [0]+[int(v) for v in rgb12(P*17)]
# ------------------------------------------------------------------ textures (RGB4 words) and maps
def tile(n,s,sat=1.15): return rgb12(vivid(np.asarray(load(n,(s,s)),float),sat))
def seam(a,b=10):
    """make a tile wrap: blend a border of b pixels with the other side"""
    a=a.astype(float).copy(); n=a.shape[0]
    for ax in (0,1):
        a=np.moveaxis(a,ax,0); w=np.linspace(.5,0,b)[:,None,None]; f,l=a[:b].copy(),a[-b:][::-1].copy(); a[:b]=f*(1-w)+l*w; a[-b:]=(l*(1-w)+f*w)[::-1]; a=np.moveaxis(a,0,ax)
    return a
def textures():
    t1=rgb12(vivid(seam(np.asarray(load('tex1',(64,64)),float),6),1.2)); t5=rgb12(vivid(seam(np.asarray(load('tex5',(128,128)),float),10),1.15))
    # the turret eye, wrapped on a ball: v is the distance from the pupil, u the angle
    e=np.asarray(load('eye',(256,205)),float); T=np.zeros((64,64,3))
    for v in range(64):
        for u in range(64):
            r=v/63*100; an=u*2*np.pi/64; T[v,u]=e[int(102+r*np.sin(an)),int(128+r*np.cos(an))]
    bark=vivid(seam(np.asarray(load('tex5',(64,64)),float),6),1.2)
    for n,t in (('skin',t1),('t2',tile('tex2',64)),('t3',tile('tex3',64)),('t4',tile('tex4',64)),('roto',t5)): (DATA/f'{n}.bin').write_bytes(lz(be(t)))
    # square textures side by side for the cube: 256 x 64
    (DATA/'faces.bin').write_bytes(lz(be(np.concatenate([tile('tex2',64),tile('tex3',64),tile('tex4',64),t1],1))))
    bg=np.asarray(load('forest',(80,64)),float); (DATA/'stage.bin').write_bytes(lz(be(rgb12(vivid(bg*.8,1.2)))))
    face=np.asarray(load('eye',(80,64)),float); (DATA/'face.bin').write_bytes(lz(be(rgb12(vivid(face*.75,1.1)))))
OP=0x34e8; REG=[0,1,3,4,5,6]                          # move.w d16(An),(a2)+
def mapfile(name,u,v,sh):
    """a map: for every one of 80 x 64 pixels which texel, seen through which address register. Written as 68000 code"""
    u=np.floor(u).astype(int)&63; v=np.floor(v).astype(int)&63; op=OP+np.array(REG)[sh]; d=v*256+u*2
    (DATA/f'{name}.bin').write_bytes(lz(be(op)+be(d)))
def dither(s,n): y,x=np.mgrid[:64,:80]; return np.clip(np.floor(s+ham.BAY[y%4,x%4]*.6+.5),0,n-1).astype(int)
def maps():
    y,x=np.mgrid[:64,:80]; x=x-39.5; y=y-31.5
    a=np.arctan2(y,x); r=np.hypot(x,y); rr=r*(1+.16*np.cos(a*5)); z=1500/np.maximum(rr,2.2)
    mapfile('tun1',a/2/np.pi*128+z*.10,z*.55,dither(np.clip((z-26)/42,0,5),6))
    # a corridor with four curved walls
    k=(np.abs(x)**3+np.abs(y*1.15)**3)**(1/3); z=1400/np.maximum(k,2.0); sq=a+np.pi/4
    mapfile('tun2',a/2/np.pi*128,z*.62,dither(np.clip((z-28)/40,0,5),6))
# the turning eye needs its own map: longitude/latitude of a ball whose axis is horizontal
def ball():
    y,x=np.mgrid[:64,:80]; x=x-39.5; y=y-31.5; R=29.; r=np.hypot(x,y); m=r<R; zz=np.sqrt(np.maximum(R*R-r*r,0))
    lon=np.arctan2(x,zz); lat=np.arcsin(np.clip(y/R,-1,1)); l=np.clip((x*-.45+y*-.6+zz*.66)/R,0,1)
    u=32+lon/np.pi*64*.75; v=32+lat/np.pi*64*.9; s=dither((1-l)*4.6,5)
    op=np.where(m,OP+np.array(REG)[s],OP+REG[5]); d=np.where(m,(np.floor(v).astype(int)&63)*256+(np.floor(u).astype(int)&63)*2,((y+31.5)*160+(x+39.5)*2).astype(int))
    (DATA/'ball.bin').write_bytes(lz(be(op)+be(d)))
    e=np.asarray(load('eye',(320,256)),float); T=np.zeros((64,64,3))        # the eye seen flat, 64 x 64, skin around it
    yy,xx=np.mgrid[:64,:64]; T=e[np.clip(128+(yy-32)*3.6,0,255).astype(int),np.clip(160+(xx-32)*3.6,0,319).astype(int)]
    (DATA/'eyetex.bin').write_bytes(lz(be(rgb12(vivid(seam(T,8),1.15)))))
# ------------------------------------------------------------------ the canyon: height (0..63) and colour per cell, 128 x 128, wrapping
def canyon():
    H_,c=canyon_.canyon(); (DATA/'canyon.bin').write_bytes(lz(be((H_*2)|(c<<9)))); (DATA/'sky.bin').write_bytes(lz(be(canyon_.sky()))); print('canyon',(DATA/'canyon.bin').stat().st_size,(DATA/'sky.bin').stat().st_size)
# ------------------------------------------------------------------ lamps: four-bit pictures in planes, 640 x 128
def lamps():
    y,x=np.mgrid[:128,:640]; r=np.hypot((x-319.5),(y-63.5)*4)
    b=ham.BAY[y%4,x%4]
    s=np.clip(16.5*np.clip(1-(r/112)**2  ,0,1)**.8,0,15); s=np.clip(np.floor(s+b*.8+.5),0,15).astype(int)
    q=np.clip(1-(r/330),0,1)**.6*(7.5+7.5*np.cos(r/330*2*np.pi*9*(1+r/900))); q=np.clip(np.floor(q+b*.6+.5),0,15).astype(int)
    (DATA/'disc.bin').write_bytes(lz(ham.planar(s,4))); (DATA/'rings.bin').write_bytes(lz(ham.planar(q,4)))
    # three plates of one photograph, 384 x 64 each: red, green, blue
    p=vivid(np.asarray(load('cube',(320,64)),float),1.15); f=np.zeros((64,384,3)); f[:,32:352]=p; yy,xx=np.mgrid[:64,:384]; out=b''
    for c in (0,1,2): out+=ham.planar(np.clip(np.floor(f[...,c]/17+ham.BAY[yy%4,xx//4%4]*.5+.5),0,15).astype(int),4)
    (DATA/'plates.bin').write_bytes(lz(out))
# ------------------------------------------------------------------ captions
CH=30
def caption(txt,size=12):
    f=ImageFont.truetype(str(FONTS/'seguisb.ttf'),size+2); im=Image.new('L',(128,CH)); d=ImageDraw.Draw(im); d.fontmode='1'; L=txt.split('|')
    for i,l in enumerate(L):
        w=d.textlength(l,font=f); assert w<=126,(l,w); d.text((round(64-w/2),(-2 if len(L)==2 else 5)+i*14),l,font=f,fill=255)
    a=np.asarray(im)>0; o=np.zeros_like(a)
    for dy in (-1,0,1):
        for dx in (-1,0,1): o|=np.roll(np.roll(a,dy,0),dx,1)
    ix=np.where(a,1,np.where(o,2,0)); return [int(''.join(str(int(b)) for b in (ix[y,s*16:s*16+16]>>p)&1),2) for s in range(8) for y in range(CH) for p in (0,1)]
from cues import CUES
def arr(n,a,t='u16'):
    a=np.asarray(a).astype(int); d=''.join(f'[{k}]' for k in a.shape)
    def f(x): return '{'+','.join(f(y) for y in x)+'}' if x.ndim>1 else '{'+','.join(map(str,x))+'}'
    return f'static const {t} {n}{d}={f(a)};\n'
def hx(h): return np.array([(h>>8)*17,(h>>4&15)*17,(h&15)*17],float)
def grad(st,n):
    p=np.linspace(0,len(st)-1,n); i=np.minimum(p.astype(int),len(st)-2); s=np.array([hx(c) for c in st]); return rgb12(s[i]+(s[i+1]-s[i])*(p-i)[:,None])
def tables(flypal):
    o='// generated by gen.py\n#pragma once\n#include "hw.h"\ntypedef struct{u16 t0,t1,id,x,y;}Cue;\ntypedef struct{u32 off,loop;u16 len,looplen;u8 kick,pad;}Ins;typedef struct{u8 ins,vol;u16 per;}Cell;\n'
    t=np.arange(1024)*2*np.pi/1024; o+=arr('sine',np.round(16384*np.sin(t)),'s16')+arr('flypal',flypal)+f'#define FLYW {FW}\n#define FLYH {FH}\n'
    cd=[]; cu=[]
    for i,(a,c,y,s) in enumerate(CUES): cd+=caption(s); cu.append((round(a*112),round(c*112),i,96,y))
    o+=f'#define CAPH {CH}\n#define NCUE {len(cu)}\n'+arr('capdata',cd)+'static const Cue cues[]={'+','.join('{'+','.join(map(str,c))+'}' for c in cu)+'};\n'
    # hues for the skin: red and blue of a colour wheel whose green the picture already has; three moods
    a=np.arange(256)*2*np.pi/256; w=lambda x:np.clip(np.round(7.5+9.5*np.cos(x)),0,15).astype(int)
    o+=arr('hue',[np.concatenate([h]*5) for h in ((w(a)<<8)|w(a+np.pi*.75),(w(a)<<8)|w(2*a+1),(w(2*a)<<8)|w(3*a+2))])
    # worlds without blue, without red, without green: ramps for the vines, 4 faces x 64 angles
    vp=[]
    for f in ([0xfe0,0xf60,0xad0,0xf30],[0x0fc,0x06f,0x0f6,0x0cf],[0xf0f,0xf06,0x80f,0xf0a]):
        for c in f:
            an=(np.arange(64)/63-.5)*np.pi; l=np.clip(.18+.9*np.cos(an+.5)**3,0,1.1); vp.append(rgb12(np.clip(hx(c)[None]*l[:,None]+(255*np.clip(l-.93,0,1)*2.0)[:,None]*(hx(c)>0),0,255)))
    o+=arr('vinepal',np.array(vp).reshape(3,4,64))
    o+=arr('auramp',[grad(s,128) for s in ((0x013,0x027,0x035),(0x05a,0x0a8,0x0c6),(0x0ff,0x0fc,0x0f9),(0x09c,0x07b,0x05a),(0x026,0x028,0x017))])
    o+=arr('solcol',np.ravel(solid.SETS))+arr('solsky',np.ravel([grad(s,200) for s in solid.SKY]))
    o+=arr('cancol',canyon_.colours().ravel())
    o+=arr('rayz',canyon_.RAYZ,'s16')+''.join(f'#define {n} {v}\n' for n,v in (('RSTEPS',canyon_.STEPS),('CAM',canyon_.CAM),('ZOOM',canyon_.ZOOM),('HORIZON',canyon_.HORIZON),('FOGS',canyon_.FOGS)))
    # cube: corners and faces; which texture each face shows
    o+=arr('dbgbar',[0,4,8,12,20,24,32,36,44,48,52,60,64,72,76,84,200])
    o+='static const s8 cubev[8][3]={'+','.join('{%d,%d,%d}'%((i&1)*2-1,(i>>1&1)*2-1,(i>>2)*2-1) for i in range(8))+'};\n'
    o+='#include "song.h"\n'; (H/'src/tables.h').write_text(o)
PICS=['title','trunk','eye','lamps','cube','night']; HELD=['latent','hero']
def job(n): return n,(sham(n) if n in PICS else held(n))
if __name__=='__main__':
    c=DATA/'art.json'; st=json.loads(c.read_text()) if c.exists() else {}
    if '--art' in sys.argv:
        i=sys.argv.index('--art'); w=sys.argv[i+1].split(',') if len(sys.argv)>i+1 else PICS+HELD+['fly','data']
        for n in w:
            if n=='fly': st['fly']=fly()
            elif n=='data': textures(); maps(); ball(); canyon(); lamps(); (DATA/'solid.bin').write_bytes(lz(solid.packed()))
            else: st[n]=job(n)[1]
        if c.exists(): st={**json.loads(c.read_text()),**{k:v for k,v in st.items() if k in w}}
        c.write_text(json.dumps(st))
    tables(st['fly']); names=json.loads((H/'order.json').read_text())
    (H/'disk.json').write_text(json.dumps({'main_pack':'lz','opt':'-O2','files':[{'name':a,'path':f'data/{a}.bin','pack':False} for a in names]},indent=1))
    print(sum((DATA/f'{a}.bin').stat().st_size for a in names),{a:(DATA/f'{a}.bin').stat().st_size for a in names})
