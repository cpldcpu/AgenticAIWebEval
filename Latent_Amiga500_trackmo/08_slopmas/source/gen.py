"""MERRY SLOPMAS data -> data/*.bin, src/tables.h, disk.json. python gen.py [parts]   Needs numpy, scipy, numba, Pillow; movies.py also shapely."""
import sys, json, math; from pathlib import Path
import numpy as np; from PIL import Image, ImageDraw, ImageFont; from scipy import ndimage as ni
H=Path(__file__).resolve().parent; ART=H/'art/codex'; DATA=H/'data'; DATA.mkdir(exist_ok=True); (H/'art/ocs').mkdir(exist_ok=True)
sys.path.insert(0,str(H.parents[1]/'tools')); from lzmain import encode as lz
FONTS=Path('C:/Windows/Fonts'); W,VH=320,208
def be(a): return np.asarray(a).astype('>u2').tobytes()
def load(n): return Image.open(ART/(n+'.png')).convert('RGB')
def arr(n,a,t='u16'): a=np.asarray(a); d=''.join('[%d]'%x for x in a.shape); f=lambda v:'{'+','.join(f(x) if v.ndim>1 else str(int(x)) for x in v)+'}'; return f'static const {t} {n}{d}={f(a)};\n'
def hx(c): return np.array([(c>>8&15)*17,(c>>4&15)*17,(c&15)*17],float)
def rgb12(a): q=np.clip(np.floor(np.asarray(a,float)/17+.5),0,15).astype(int); return q[...,0]<<8|q[...,1]<<4|q[...,2]
def grad(stops,n):
    x=np.linspace(0,1,n); p=[s[0] for s in stops]; return np.stack([np.interp(x,p,[hx(s[1])[k] for s in stops]) for k in range(3)],-1)
def lab(c):
    c=np.asarray(c,float)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    l=c@np.array([[.4122214708,.2119034982,.0883024619],[.5363325363,.6806995451,.2817188376],[.0514459929,.1073969566,.6299787005]])
    return np.cbrt(np.maximum(l,0))@np.array([[.2104542553,1.9779984951,.0259040371],[.7936177850,-2.4285922050,.7827717662],[-.0040720468,.4505937099,-.8086757660]])
def snap(c): return np.clip(np.round(np.asarray(c,float)/17),0,15)*17
def vivid(im,k=1.12,c=1.05):
    a=np.asarray(im,float); g=a.mean(-1,keepdims=True); return np.clip((g+(a-g)*k-128)*c+130,0,255)
def quant(a,fixed,n,dith=.4,mask=None,seed=1):
    """k-means in Oklab on the 4096 colours; `fixed` colours stay first, n in all; error diffusion. mask: pixels that count"""
    a=np.asarray(a,float); h,w=a.shape[:2]; m=np.ones((h,w),bool) if mask is None else mask; P=a[m]; rng=np.random.default_rng(seed); P=P[rng.choice(len(P),min(len(P),14000),replace=False)]; L=lab(P)
    pal=[np.asarray(f,float) for f in fixed]; f0=len(pal); d=np.min([((L-lab(p))**2).sum(1) for p in pal],0) if pal else np.ones(len(P))
    while len(pal)<n: k=rng.choice(len(P),p=d/d.sum()); pal.append(P[k]); d=np.minimum(d,((L-L[k])**2).sum(1))
    pal=np.array(pal)
    for _ in range(25):
        D=((L[:,None]-lab(pal)[None])**2).sum(2); q=D.argmin(1)
        for i in range(f0,n):
            z=q==i
            if z.any(): pal[i]=P[z].mean(0)
            else: pal[i]=P[D.min(1).argmax()]
    pal=snap(pal); PL=lab(pal); out=np.zeros((h,w),np.uint8); err=np.zeros((h+1,w+2,3))
    for y in range(h):
        s=1 if y%2==0 else -1
        for x in range(w)[::s]:
            if not m[y,x]: continue
            v=np.clip(a[y,x]+err[y,x+1],0,255); k=((PL-lab(v))**2).sum(1).argmin(); out[y,x]=k; e=(v-pal[k])*dith
            err[y,x+1+s]+=e*7/16; err[y+1,x+1-s]+=e*3/16; err[y+1,x+1]+=e*5/16; err[y+1,x+1+s]+=e/16
    return out,pal
def planar(ix,n): return b''.join(np.packbits((ix>>p)&1,axis=1).tobytes() for p in range(n))
def inter(ix,n): return np.stack([np.packbits((ix>>p)&1,axis=1) for p in range(n)],1).tobytes()      # row by row, plane after plane
def save(n,ix,pal): Image.fromarray(np.asarray(pal)[ix].astype(np.uint8)).save(H/f'art/ocs/{n}.png')
def key(a): a=np.asarray(a,int); return (a[...,0]>140)&(a[...,2]>140)&(a[...,1]<120)&(abs(a[...,0]-a[...,2])<100)
def cut(n,w,h=None,out=(17,17,51)):
    """a magenta-keyed drawing, cropped and resized -> rgb, mask"""
    im=load(n); k=key(im); ys,xs=np.where(~k); a=np.asarray(im).copy(); a[k]=out; b=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1); h=h or round(w*(b[3]-b[1])/(b[2]-b[0]))
    return np.asarray(Image.fromarray(a).crop(b).resize((w,h),Image.LANCZOS),float),np.asarray(Image.fromarray((~k*255).astype(np.uint8)).crop(b).resize((w,h),Image.LANCZOS))>120
def frame(n): im=load(n); w,h=im.size; c=round(w*VH/W); return im.crop((0,(h-c)//2,w,(h-c)//2+c))
# ---------------------------------------------------------------- pictures
def ham(n):
    import ham as H6
    im=frame(n)
    if n=='letter':
        d=ImageDraw.Draw(im); f=ImageFont.truetype(str(FONTS/'segoeprb.ttf'),104); y=95
        for s,x in (('Dear machine,',215),('please bring me',240),('a train.',240),('Thank you!',330)): d.text((x,y),s,font=f,fill=(150,20,30)); y+=185
        im=im.rotate(0)
    a=vivid(im.resize((W,VH),Image.LANCZOS)); o,p,s,e=H6.encode(a,dith=.45); Image.fromarray(s).save(H/f'art/ocs/{n}.png'); ex=[]
    for y in range(VH):
        fu={r:(np.where(o[y]==r)[0][0] if (o[y]==r).any() else 400) for r in range(1,16)}; ex+=[r<<12|int(p[y,r]) for r in sorted(range(1,16),key=lambda r:fu[r])]
    (DATA/f'{n}.bin').write_bytes(lz(H6.planar(o)+be(ex))); print(n,'rms %.1f'%e); return {}
LY=58
def latent():
    a,m=cut('latent',306); h=len(a); full=np.zeros((VH,W,3))+[17,17,51]; M=np.zeros((VH,W),bool); full[LY:LY+h,7:313]=vivid(a,1.15); M[LY:LY+h,7:313]=m
    ix,pal=quant(full,[(0,17,51)],16,.3,M); z=M&(ix==0); PL=lab(pal[1:]); ix[z]=((lab(full[z])[:,None]-PL[None])**2).sum(2).argmin(1)+1; save('latent',ix,pal)
    M[VH-1]=True; (DATA/'latent.bin').write_bytes(lz(planar(ix,4)+planar(M.astype(int),1))); return {'latpal':rgb12(pal).tolist()}
ROLLH=652
def roll():
    t=load('paper').resize((160,160),Image.LANCZOS); T=np.asarray(t,float); a=np.tile(T,(5,2,1))[:ROLLH].copy(); im=Image.fromarray(a.astype(np.uint8)); im=im.resize((960,ROLLH*3),Image.LANCZOS); d=ImageDraw.Draw(im)
    y=12
    for l in ('MERRY','CHIRSTMSA','MARRY','CHRISTMAS','MERRY','CRITSMASS','MERRY','CHIPMUNKS'):
        s=60
        while True:
            f=ImageFont.truetype(str(FONTS/'COOPBL.TTF'),s*3); b=d.textbbox((0,0),l,font=f)
            if b[2]-b[0]<900: break
            s-=1
        x=480-(b[0]+b[2])/2; yy=(y+24)*3-(b[1]+b[3])/2
        for r,c in ((16,(0,17,51)),(0,(255,238,204))): d.text((x+(5 if r else 0),yy+(7 if r else 0)),l,font=f,fill=c,stroke_width=r,stroke_fill=c)
        y+=50 if l in('MERRY','MARRY') else 58
    print('title at',y); a=np.asarray(im.resize((W,ROLLH),Image.LANCZOS),float).copy(); l,m=cut('slopmas',286,194); y0=ROLLH-VH+6; hole=ni.binary_dilation(m,iterations=3); q=a[y0:y0+194,17:303]; q[hole]=[0,17,51]; q[m]=vivid(l)[m]
    ix,pal=quant(vivid(a,1.1),[(0,17,51)],16,.3); save('roll',ix,pal); (DATA/'roll.bin').write_bytes(lz(inter(ix,4))); return {'rollpal':rgb12(pal).tolist()}
def deerland():
    im=load('mount'); w,h=im.size; A=np.asarray(im).astype(float); best=(1e18,0,0)
    for x0 in range(0,w//4,4):                  # the cut where the left and the right end fit best
        for x1 in range(w*3//4,w-24,4): e=((A[:,x0:x0+24]-A[:,x1:x1+24])**2).mean(); best=min(best,(e,x0,x1))
    e,x0,x1=best; print('seam',best); f=np.linspace(0,1,24)[None,:,None]; hard=A[:,x0:x1].copy(); hard[:,:24]=np.where(f>.5,A[:,x0:x0+24],A[:,x1:x1+24]); im=Image.fromarray(hard.astype(np.uint8)); w=x1-x0; k=key(im); top=np.where((~k).any(1))[0][0]; hh=127; a=np.asarray(im).copy(); a[k]=[17,34,85]
    a=np.asarray(Image.fromarray(a).crop((0,int(top),w,h)).resize((640,hh),Image.LANCZOS),float); m=np.asarray(Image.fromarray((~k*255).astype(np.uint8)).crop((0,int(top),w,h)).resize((640,hh),Image.LANCZOS))>128
    G=52; ix,pal=quant(vivid(a,1.1),[(0,0,0)],8,.12,m); o=lab(pal)[:,0]; order=[0]+sorted(range(1,8),key=lambda i:o[i]); inv=np.argsort(order); ix=inv[ix].astype(np.uint8); pal=pal[order]
    # snow in perspective: every line has its own scale, and its own speed
    rng=np.random.default_rng(5); g=np.zeros((G,640),np.uint8)
    for y in range(G):
        z=1/(y+9); n=sum(np.sin(np.arange(640)*2*np.pi*k/640+p)*q for k,p,q in [(max(1,round(640*z*f*1.0)),ph,am) for f,ph,am in ((1.3,1,1),(2.9,2,.7),(6.1,4,.5),(11,5,.35))]); n+=rng.normal(size=640)*.25
        g[y]=np.where((n>1.1)|(n<-1.3),6,7)
    MT=hh-22; ix=np.concatenate([ix[:MT],g]); print('mount rows',MT,'ground',G); save('mount',ix,pal)
    b=[np.packbits((ix>>p)&1,axis=1) for p in range(3)]; b=np.stack([np.concatenate([x,x[:,:42]],1) for x in b],1).tobytes()   # 122 bytes a row
    c,mk=cut('moon',48,48); mi,mp=quant(c,[(0,0,0)],16,.3,mk); s=b''
    for x in range(3):
        col=mi[:,x*16:x*16+16]; pl=[np.packbits((col>>p)&1,axis=1) for p in range(4)]
        for u,v in ((0,1),(2,3)): s+=bytes(4)+np.concatenate([pl[u],pl[v]],1).tobytes()+bytes(4)
    (DATA/'deerland.bin').write_bytes(lz(b+s)); return {'mountpal':rgb12(pal).tolist(),'moonpal':rgb12(mp).tolist(),'#MT':MT,'#GROUND':G}
FIRE=grad([(0,0x000),(.13,0x200),(.3,0x710),(.5,0xd30),(.68,0xf80),(.85,0xfd4),(1,0xffc)],16)
def hearth():
    a=np.asarray(frame('hearth').resize((W,VH),Image.LANCZOS),float); blk=a.max(-1)<26; clean=a; blk=ni.binary_opening(blk,np.ones((9,9))); lb,n=ni.label(blk); s=ni.sum(blk,lb,range(1,n+1)); ys,xs=np.where(lb==1+int(np.argmax(s))); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; print('hole',x0,x1,y0,y1)
    x0=(x0+7)//8*8-8 if x0%8>5 else x0//8*8; x1=(x1+7)//8*8; LOG=14; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((W*4,VH*4),Image.LANCZOS); d=ImageDraw.Draw(im); d.rectangle((x0*4,(y1-LOG)*4,x1*4-1,y1*4-1),fill=(20,8,4))
    for lx,ly,lw,c in ((x0+18,y1-10,122,(92,48,24)),(x0+34,y1-15,104,(120,66,30)),(x0+8,y1-5,66,(74,38,20)),(x1-78,y1-5,68,(80,42,22))):
        d.rounded_rectangle((lx*4,(ly-5)*4,(lx+lw)*4,(ly+5)*4),20,fill=c); d.line((lx*4+12,(ly-4)*4,(lx+lw)*4-30,(ly-4)*4),fill=(200,104,40),width=6); d.ellipse(((lx+lw-9)*4,(ly-5)*4,(lx+lw)*4,(ly+5)*4),fill=(214,150,80)); d.ellipse(((lx+lw-7)*4,(ly-3)*4,(lx+lw-2)*4,(ly+3)*4),outline=(120,70,36),width=4)
    a=np.asarray(im.resize((W,VH),Image.LANCZOS),float).copy(); y1-=LOG; m=np.ones((VH,W),bool); m[y0:y1,x0:x1]=False
    ix,pal=quant(vivid(a,1.05),snap(FIRE),32,.35,m); z=m&(ix==0)&(a.sum(-1)>60); ix[~m]=0; save('hearth',ix,pal); (DATA/'hearth.bin').write_bytes(lz(planar(ix,5)))
    return {'hearthpal':rgb12(pal).tolist(),'#HX':x0//8,'#HW':(x1-x0)//8,'#HY':y0,'#HH':(y1-y0)//2}
# ---------------------------------------------------------------- the tree
SIZES=[14,16,18,20,22,24,27,30]
def balls():
    """glass baubles with an outline: 4 planes and a mask; every plane row 3 words, room for the shift"""
    raw=b''; prev=np.zeros((4*34,8*48),np.uint8); cols=[[2,3,4,5],[6,7,8,9],[10,11,12,13],[1,1,2,14]]; BAL=[]
    for c in range(5):
        for si,s in enumerate(SIZES):
            y,x=np.mgrid[0:s,0:s]; u=(x-(s-1)/2)/(s/2); v=(y-(s-1)/2)/(s/2); r=np.hypot(u,v); ix=np.zeros((s,48),np.uint8)
            if c<4:
                nz=np.sqrt(np.maximum(0,1-r*r)); l=np.clip(-.45*u-.62*v+.64*nz,0,1)+.28*np.clip(.6*u+.6*v-.35,0,1)*(r>.7); lev=np.clip((l*4.2+((x+y)%2)*.35-.2),0,3).astype(int); q=np.array(cols[c])[lev]; q[(u+.34)**2+(v+.42)**2<.035]=15; q[r>1-1.7/s*1.0]=1; ix[:,:s]=np.where(r<=1.0,q,0)
            else:
                an=np.arctan2(u,-v); rr=.45+.55*np.abs(np.cos(an*2.5))**1.5; q=np.where(r<rr*.55,15,np.where((np.floor(an*5/np.pi+10)%2)>0,8,9)); ix[:,:s]=np.where(r<=rr,q,np.where(r<=rr+.13,1,0)); ix[:,:s][r>1.02]=0
            if c<4 and True: prev[c*34:c*34+s,si*48:si*48+48]=ix
            raw+=inter(ix,4); m=np.packbits(ix>0,axis=1); raw+=np.stack([m]*4,1).tobytes()
    pal=[hx(c) for c in (0x013,0x001,0x501,0xa12,0xe33,0xf88,0x630,0xb70,0xfb2,0xfe8,0x032,0x162,0x2a4,0x9e8,0x347,0xfff)]; save('balls',prev,pal)
    (DATA/'balls.bin').write_bytes(lz(raw)); off=[0]
    for s in SIZES: off.append(off[-1]+s*48)
    # a cone of 57 on a golden-angle spiral, evenly spread over its surface; the star on top
    P=[]; n=57
    for i in range(n): k=math.sqrt((i+.6)/n); a=i*2.39996; r=74*k; P.append((r*math.cos(a),-82+158*k,r*math.sin(a),(0,1,2)[(i*7+i//5)%3]))
    P=P[::-1]; P.append((0,-97,0,4))
    return {'ballpal':rgb12(pal).tolist(),'s16 treepts':[[round(x) for x in p] for p in P],'u8 ballh':SIZES,'u16 balloff':off,'#BALLSET':off[-1]}
# ---------------------------------------------------------------- candy canes
def canes():
    """two striped sticks, lit from the left, at 32 turns: 3 planes of 8 bytes each, the stick in the middle"""
    out=b''; prev=[]
    for R in (27.5,14.5):
        for ph in range(32):
            x=np.arange(64)-31.5; u=x/R; a=np.arcsin(np.clip(u,-1,1)); s=((a/np.pi+ph/32)%1)*2%1; l=-.5*u+.75*np.cos(a); red=(s<.42)|(np.abs(s-.71)<.05); lev=np.clip(np.floor(l*3.3+.25),0,2).astype(int)
            q=np.where(red,np.array([1,2,3])[lev],np.array([4,5,6])[lev]); q=np.where(np.abs(u+.45)<1.6/R,6,q); q=np.where(np.abs(u)<=1,q,0); q=np.where((np.abs(x)<=R+1.2)&(np.abs(x)>R-.6),7,q)
            if R<20: q=np.where(np.abs(u)>1,0,np.where(red,1,np.where(lev==2,3,2)))      # two planes will do
            prev.append(q); out+=b''.join(np.packbits((q.astype(np.uint8)>>p)&1).tobytes() for p in range(3))
    save('cane',np.repeat(np.array(prev),4,0),[hx(c) for c in (0x133,0x712,0xc12,0xf45,0x99b,0xdde,0xfff,0x201)]); (DATA/'canes.bin').write_bytes(lz(out)); return {}
# ---------------------------------------------------------------- the frame: font, snow, drift, pines
def font():
    f=ImageFont.truetype(str(FONTS/'consolab.ttf'),15); out=[]
    for c in range(32,128):
        ch={126:'…',94:'✻',96:'·'}.get(c,chr(c)); im=Image.new('L',(32,64)); d=ImageDraw.Draw(im); g=f
        if c==127: a=np.zeros((16,8)); a[2:13,1:7]=255
        elif ch=='✻':
            for k in range(3): a=k*math.pi/3; d.line([(16-14*math.sin(a),30-14*math.cos(a)),(16+14*math.sin(a),30+14*math.cos(a))],255,5)
            a=np.asarray(im.resize((8,16),Image.BOX),float)
        else:
            im=Image.new('L',(8,16)); d=ImageDraw.Draw(im); d.text((0,-1),ch,255,font=g); a=np.asarray(im,float)
        q=np.digitize(a,[50,125,205]); out.append(np.stack([np.packbits(q&1,axis=1)[:,0],np.packbits(q>>1&1,axis=1)[:,0]],1).ravel())
    return out
def small():
    f=ImageFont.truetype(str(FONTS/'consolab.ttf'),12); thin=ImageFont.truetype(str(FONTS/'consola.ttf'),12); out=[]
    for c in range(32,128):
        ch={126:'…',94:'*',96:'·'}.get(c,chr(c)); im=Image.new('L',(8,10)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((0,-1),ch,255,font=thin if ch=='m' else f); out.append(np.packbits(np.asarray(im)>0,axis=1)[:,0])
    return out
def edge():
    x=np.arange(W); h=10+5*np.sin(x*2*np.pi/320*2+1)+3*np.sin(x*2*np.pi/320*5)+1.5*np.sin(x*2*np.pi/320*11+2); y=np.arange(26)[:,None]; rng=np.random.default_rng(2); return np.packbits((y>h+rng.integers(-1,2,W)*.7)|((y>h-5)&(rng.random((26,W))<.16)),axis=1)
def pines():
    m=np.zeros((64,W),bool); rng=np.random.default_rng(8); xs=[14,38,70,96,128,226,252,280,304]
    for x0 in xs:
        h=int(rng.integers(26,56)); yy=np.arange(64)
        for y in range(64-h,64): r=((y-(64-h))%11)*.55+(y-(64-h))*.27; m[y,max(0,int(x0-r)):min(W,int(x0+r)+1)]=True
    hill=52+5*np.sin(np.arange(W)*.021+1); m|=np.arange(64)[:,None]>hill; return np.packbits(m,axis=1)
def badges():
    f=ImageFont.truetype(str(FONTS/'verdanab.ttf'),13); out=[]
    for k in range(1,7):
        im=Image.new('L',(16,17)); d=ImageDraw.Draw(im); d.fontmode='1'; b=d.textbbox((0,0),str(k),font=f); d.text((7.5-(b[0]+b[2])/2,8-(b[1]+b[3])/2),str(k),255,font=f); t=np.asarray(im)>0
        y,x=np.mgrid[0:17,0:16]; r=np.hypot(x-7.5,(y-8)*.95); q=np.where(r<=8,1,0); q=np.where(r<=6.6,2,q); q=np.where(t,3,q)      # rim 1, disc 2, digit 3
        out.append(np.stack([np.packbits(q&1,axis=1),np.packbits(q>>1,axis=1)],1).reshape(-1,2)@[256,1])
    return out
def sleigh():
    c,m=cut('sleigh',96); P=np.array([[86,28,8],[218,6,34],[254,228,154]],float); d=((c[...,None,:]-P)**2).sum(-1); q=np.where(m,d.argmin(-1)+1,0); print('sleigh',q.shape); save('sleigh',q,[[17,17,51]]+[hx(x) for x in (0x851,0xd12,0xfd9)])
    return np.stack([np.stack([np.packbits(q[:,x*16:x*16+16]>>p&1,axis=1).reshape(-1,2)@[256,1] for p in (0,1)],1) for x in range(6)])
CUES=json.loads((H/'thoughts.json').read_text(encoding='utf8'))
def tables(st):
    o='// generated by gen.py\n#pragma once\n#include "hw.h"\ntypedef struct{u32 off,loop;u16 len,looplen;u8 kick,pad;}Ins;typedef struct{u8 ins,vol;u16 per;}Cell;\ntypedef struct{u16 t0;const char *verb,*a,*b;}Cue;\n'
    a=np.arange(1024)*2*np.pi/1024; o+=arr('sine',np.round(np.sin(a)*16384),'s16')
    for d in st.values():
        for k,v in d.items():
            if k[0]=='#': o+=f'#define {k[1:]} {int(v)}\n'
            else: t,n=k.split() if ' ' in k else ('u16',k); o+=arr(n,v,t)
    o+=arr('font',font(),'u8')+arr('small',small(),'u8')+arr('dune',edge(),'u8')+arr('pines',pines(),'u8')+arr('badge',badges())+arr('sleigh',sleigh())
    o+=arr('night',rgb12(grad([(0,0x002),(.35,0x013),(.7,0x126),(1,0x449)],26)))+arr('aurora_',rgb12(grad([(0,0x003),(.4,0x015),(.75,0x248),(1,0x97a)],26)))
    R=112; y=np.arange(VH)-103.5; th=R*np.arcsin(y/R); o+=arr('bend',np.round(th-th[0]),'s16')+arr('shade',np.round(16*(1-np.clip(np.cos(np.arcsin(y/R)+.35),.12,1))**1.0),'u8')
    o+=f'#define NCUE {len(CUES)}\n'
    for c in CUES: assert max(len(c[2]),len(c[3]))<=38,c
    e=lambda s:'"'+s.replace('"','\\"')+'"'
    o+='static const Cue cues[]={'+','.join('{%d,%s,%s,%s}'%(round(c[0]*96),e(c[1]),e(c[2]),e(c[3])) for c in CUES)+'};\n'
    o+=arr('dbgbar',[0,4,12,20,28,38,46,54,62,70,76,200,201,202,203,204])+'#include "song.h"\n'; (H/'src/tables.h').write_text(o,encoding='utf8')
HAMS=['santa6','santam','letter','train','train2','village']
PARTS=dict(latent=latent,roll=roll,deerland=deerland,hearth=hearth,balls=balls,canes=canes)
def movies(n):
    import movies as M
    return M.build(n,DATA,lz)
def job(n): return n,(ham(n) if n in HAMS else movies(n) if n in ('deer','gift') else PARTS[n]())
ORDER=['snd0','latent','snd1','roll','santa6','santam','deer','deerland','balls','letter','train','train2','gift','canes','hearth','village']
if __name__=='__main__':
    from multiprocessing import Pool
    c=DATA/'state.json'; st=json.loads(c.read_text()) if c.exists() else {}; w=sys.argv[1:] or [n for n in ORDER if n[:3]!='snd']; w=[n for n in w if n!='text']
    if w:
        with Pool(min(5,len(w))) as P:
            for n,d in P.imap_unordered(job,w): st[n]=d
    c.write_text(json.dumps(st,default=int)); tables(json.loads(c.read_text()))
    names=[n for n in ORDER if (DATA/f'{n}.bin').exists()]; (H/'disk.json').write_text(json.dumps({'main_pack':'lz','opt':'-O2','files':[{'name':a,'path':f'data/{a}.bin','pack':False} for a in names]},indent=1))
    z={a:(DATA/f'{a}.bin').stat().st_size for a in names}; print(sum(z.values()),z)
