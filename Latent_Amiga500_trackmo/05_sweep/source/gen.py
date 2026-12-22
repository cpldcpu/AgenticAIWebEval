"""SWEEP data: pictures, captions, sprites, geometry, palettes -> data/*.bin, src/tables.h. Needs numpy, scipy, Pillow."""
import sys, math, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor
H=Path(__file__).resolve().parent; ART=H/'art/codex'; DATA=H/'data'; DATA.mkdir(exist_ok=True)
sys.path.insert(0,str(H.parents[1]/'tools'))
from lzmain import encode
FONTS=Path('C:/Windows/Fonts')

def srgb2lab(c):
    c=np.asarray(c,float)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    l=c@np.array([[.4122214708,.2119034982,.0883024619],[.5363325363,.6806995451,.2817188376],[.0514459929,.1073969566,.6299787005]])
    return np.cbrt(l)@np.array([[.2104542553,1.9779984951,.0259040371],[.7936177850,-2.4285922050,.7827717662],[-.0040720468,.4505937099,-.8086757660]])
def snap(c): return np.clip(np.round(np.asarray(c)/17),0,15)*17
def quant(img,n,bg=None,dith=.45,seed=1):
    """k-means in Oklab on the 4096 colours, then a light serpentine error diffusion"""
    a=np.asarray(img,float); lab=srgb2lab(a.reshape(-1,3)); rng=np.random.default_rng(seed)
    pts=a.reshape(-1,3); sub=rng.choice(len(pts),12000,replace=False)
    pal=[np.array(bg if bg is not None else np.median(np.concatenate([a[0],a[-1]]),0))]
    P=pts[sub]; L=lab[sub]; d=((L-srgb2lab(pal[0]))**2).sum(1)
    for _ in range(n-1):                      # spread the first guess: farthest, softened
        k=rng.choice(len(P),p=d**1.0/d.sum()); pal.append(P[k]); d=np.minimum(d,((L-L[k])**2).sum(1))
    pal=np.array(pal)
    for _ in range(24):
        q=((L[:,None]-srgb2lab(pal)[None])**2).sum(2).argmin(1)
        for i in range(1,n):
            m=q==i
            if m.any(): pal[i]=P[m].mean(0)
            else:
                e=((L-srgb2lab(pal)[q])**2).sum(1); pal[i]=P[e.argmax()]
    pal=snap(pal)
    pal[0]=snap(pal[0]); PL=srgb2lab(pal)
    h,w=a.shape[:2]; out=np.zeros((h,w),np.uint8); err=np.zeros((h+1,w+2,3))
    for y in range(h):
        xs=range(w) if y%2==0 else range(w-1,-1,-1); s=1 if y%2==0 else -1
        for x in xs:
            v=np.clip(a[y,x]+err[y,x+1],0,255); k=((PL-srgb2lab(v))**2).sum(1).argmin(); out[y,x]=k
            e=(v-pal[k])*dith
            err[y,x+1+s]+=e*7/16; err[y+1,x+1-s]+=e*3/16; err[y+1,x+1]+=e*5/16; err[y+1,x+1+s]+=e/16
    return out,pal.astype(int)
def planar(ix,planes):
    return b''.join(np.packbits((ix>>p)&1,axis=1).tobytes() for p in range(planes))
def hexc(p): return (int(p[0])//17<<8)|(int(p[1])//17<<4)|int(p[2])//17

# name, word, box in 320x256 (x, y, height), colour, outline
PICS=[('point','point',(12,20,52),(255,238,204),(0,0,17)),
      ('line','line',(84,112,40),(255,238,221),(51,0,85)),
      ('plane','plane',(12,12,54),(255,221,102),(0,51,51)),
      ('solid','solid',(8,10,46),(255,221,170),(0,17,102)),
      ('time','time',(232,8,30),(221,51,0),(255,238,204)),
      ('end','good night',(14,16,34),(255,221,136),(0,0,17))]
def picture(i):
    name,word,(x,y,h),col,out=PICS[i]
    im=Image.open(ART/(name+'.png')).convert('RGB').resize((960,768),Image.LANCZOS)
    d=ImageDraw.Draw(im); f=ImageFont.truetype(str(FONTS/'COOPBL.TTF'),h*3)
    b=d.textbbox((0,0),word,font=f); px,py=x*3-b[0],y*3-b[1]
    d.text((px+6,py+6),word,font=f,fill=out); d.text((px,py),word,font=f,fill=col)
    im=im.resize((320,256),Image.LANCZOS); ix,pal=quant(im,32)
    Image.fromarray(pal[ix].astype(np.uint8)).save(H/'art'/f'{name}_ocs.png')
    raw=planar(ix,5); (DATA/f'pic{i}.bin').write_bytes(encode(raw))
    return [hexc(p) for p in pal],len(raw)
def keyed(im):
    a=np.asarray(im.convert('RGB'),int); return (a[...,0]>150)&(a[...,2]>150)&(a[...,1]<110)&(abs(a[...,0]-a[...,2])<90)
def logo(_):
    im=Image.open(ART/'logo.png').convert('RGB'); k=keyed(im); a=np.asarray(im,float).copy(); bg=np.array([0,85,102.]); a[k]=bg
    im=Image.fromarray(a.astype(np.uint8)).resize((320,256),Image.LANCZOS)
    im=im.transform(im.size,Image.AFFINE,(1,0,0,0,1,30),fillcolor=(0,85,102))
    ix,pal=quant(im,16,bg=bg,dith=.2); Image.fromarray(pal[ix].astype(np.uint8)).save(H/'art/logo_ocs.png')
    (DATA/'logo.bin').write_bytes(encode(planar(ix,4))); return [hexc(p) for p in pal]+[0]*16,0
LATENTH=148
def latent(_):
    im=Image.open(ART/'latent.png').convert('RGB'); k=keyed(im); ys,xs=np.where(~k); a=np.asarray(im,float).copy(); bg=np.array([255,0,255.]); a[k]=[17,17,51]
    box=(xs.min(),ys.min(),xs.max()+1,ys.max()+1); w=round((box[2]-box[0])*LATENTH/(box[3]-box[1])); print('latent',box,w)
    if w>306: w=306
    c=Image.fromarray(a.astype(np.uint8)).crop(box).resize((w,LATENTH),Image.LANCZOS); m=Image.fromarray((~k*255).astype(np.uint8)).crop(box).resize((w,LATENTH),Image.LANCZOS)
    full=np.zeros((LATENTH,320,3))+[17,17,51]; x=(320-w)//2-4; full[:,x:x+w]=np.asarray(c); mk=np.zeros((LATENTH,320),bool); mk[:,x:x+w]=np.asarray(m)>120
    full[~mk]=bg; ix,pal=quant(full,16,bg=bg,dith=.15)
    PL=srgb2lab(pal[1:]); fix=mk&(ix==0); ix[fix]=((srgb2lab(full[fix])[:,None]-PL[None])**2).sum(2).argmin(1)+1; ix[~mk]=0
    prev=pal[ix]; prev[~mk]=[119,51,68]; Image.fromarray(prev.astype(np.uint8)).save(H/'art/latent_ocs.png')
    (DATA/'latent.bin').write_bytes(encode(planar(ix,4))); return [hexc(p) for p in pal]+[0]*16,0
WH=48
def walker():
    im=Image.open(ART/'walk.png').convert('RGB'); k=~keyed(im); cols=np.where(k.sum(0)>1)[0]
    runs=np.split(cols,np.where(np.diff(cols)>6)[0]+1); runs=[r for r in runs if len(r)>60]; assert len(runs)==6,[len(r) for r in runs]
    rows=np.where(k.sum(1)>1)[0]; y0,y1=rows[0],rows[-1]+1; W=max(r[-1]-r[0]+1 for r in runs); s=min(64/W,WH/(y1-y0))
    fr=[]; ms=[]
    for r in runs:
        x0=r[0]; kr=k.copy(); kr[:,r[-1]+1:]=False; a=np.asarray(im,float).copy(); a[~kr]=[24,20,40]
        c=Image.fromarray(a.astype(np.uint8)).crop((x0,y0,x0+W,y1)).resize((round(W*s),round((y1-y0)*s)),Image.LANCZOS)
        m=Image.fromarray((kr*255).astype(np.uint8)).crop((x0,y0,x0+W,y1)).resize(c.size,Image.LANCZOS)
        F=Image.new('RGB',(64,WH)); F.paste(c,(0,WH-c.size[1])); M=Image.new('L',(64,WH)); M.paste(m,(0,WH-c.size[1])); fr.append(np.asarray(F)); ms.append(np.asarray(M)>110)
    ix,pal=quant(np.concatenate(fr),16,bg=(255,0,255),dith=0); ix=ix.reshape(6,WH,64)
    PL=srgb2lab(pal[1:])
    out=b''; prev=np.zeros((6,WH,64,3),np.uint8)+60
    for n in range(6):
        idx=((srgb2lab(fr[n].reshape(-1,3).astype(float))[:,None]-PL[None])**2).sum(2).argmin(1).reshape(WH,64)+1; idx[~ms[n]]=0
        prev[n][ms[n]]=pal[idx][ms[n]]
        for c in range(4):
            col=idx[:,c*16:c*16+16]; pl=[np.packbits((col>>p)&1,axis=1) for p in range(4)]
            for a,b in ((0,1),(2,3)): out+=b'\0'*4+np.concatenate([pl[a],pl[b]],1).astype(np.uint8).tobytes()+b'\0'*4
    (DATA/'walker.bin').write_bytes(out); Image.fromarray(prev.reshape(-1,64,3)).resize((192,WH*18),0).save(H/'art/walk_ocs.png')
    return [hexc(p) for p in pal],len(out)//6

# ---------- captions: two centred lines, 128 x 30, outlined
CH=30
def caption(txt):
    f=ImageFont.truetype(str(FONTS/'verdanab.ttf'),12); im=Image.new('L',(128,CH)); d=ImageDraw.Draw(im); d.fontmode='1'
    L=txt.split('|')
    for i,l in enumerate(L):
        w=d.textlength(l,font=f); assert w<=126,(l,w); d.text((round(64-w/2),(0 if len(L)==2 else 7)+i*14),l,font=f,fill=255)
    a=np.asarray(im)>0; o=np.zeros_like(a)
    for dy in (-1,0,1):
        for dx in (-1,0,1): o|=np.roll(np.roll(a,dy,0),dx,1)
    ix=np.where(a,1,np.where(o,2,0)); words=[]
    for s in range(8):
        for y in range(CH):
            for p in (0,1): words.append(int(''.join(str(int(b)) for b in (ix[y,s*16:s*16+16]>>p)&1),2))
    return words
CUES=[(10,12,'move a point:|a line'),(12,14,'move a line:|a plane'),(14,16,'move a plane:|a solid'),(16,18,'move a solid:|...?'),
 (18,20,'560 dots|two adds each'),(20,22,'tables turn|dots add'),
 (37,39,'one line|and its past'),(41,43,'55 lines|every field'),
 (54,56,'one plane|four moments'),(58,60,'every pixel|fifty times|')if 0 else(54,57,'one plane|four moments'),
 (65,68,'a solid|of glass'),(70,73,'32 faces|at once'),
 (78,80,'move a solid:|time'),(80,83,'every line|a little later'),(84,86,'one frame|24 moments'),
 (93.5,95.5,'code & music|Claude Opus 5.6'),(95.5,97,'in|Claude Code'),(97,100,'pictures|GPT Image'),(100,101.5,'greetings to all|who still sweep'),(101.5,103,'LATENT|2026')]

# ---------- numbers
def arr(n,a,t='u16',dims=''):
    a=np.asarray(a).astype(int); d=''.join(f'[{k}]' for k in a.shape)
    def f(x): return '{'+','.join(f(y) for y in x)+'}' if x.ndim>1 else '{'+','.join(map(str,x))+'}'
    return f'static const {t} {n}{d}={f(a)};\n'
def lerp(a,b,t): return [a[i]+(b[i]-a[i])*t for i in range(3)]
def rgb(h): return [(h>>8)*17,(h>>4&15)*17,(h&15)*17]
def grad(stops,n):
    out=[]
    for i in range(n):
        p=i/(n-1)*(len(stops)-1); k=min(int(p),len(stops)-2); out.append(hexc(snap(lerp(rgb(stops[k]),rgb(stops[k+1]),p-k))))
    return out
def tables(pics,walk):
    o='// generated by gen.py\n#pragma once\n#include "hw.h"\n'
    o+='typedef struct{u16 t0,t1,id,x,y,fg,bg;}Cue;\n'
    o+='typedef struct{u32 off,loop;u16 len,looplen;u8 kick,pad;}Ins;typedef struct{u8 ins,vol;u16 per;}Cell;\n'
    t=np.arange(1024)*2*np.pi/1024; o+=arr('sine',np.round(16384*np.sin(t)),'s16')
    P=[p for p,_ in pics]; o+=arr('picpal',P); o+='#define PIC_LOGO 6\n#define PIC_LATENT 7\n#define NPACK 8\n#define LATENTH '+str(LATENTH)+'\n'
    o+=arr('seasky',grad([0x013,0x115,0x425,0x834,0xd63,0xfa6],28))+arr('seawater',grad([0xa45,0x635,0x325,0x114,0x012],22))
    o+=arr('seapal',[hexc(snap(np.array(rgb(c))*.5+np.array([51,17,68])*.55)) for c in P[7][:16]])
    o+=arr('walkpal',walk[0])+f'#define WALKN 6\n#define WALKH {WH}\n#define WALKSIZE {walk[1]}\n'
    o+='#define SPECKX 69\n#define SPECKY 216\n'
    b=[]
    for y in range(12):
        r=[(x-5.5)**2+(y-5.5)**2 for x in range(12)]; b+=[int(''.join('1' if x<12 and r[x]<20 else '0' for x in range(12))+'0000',2),int(''.join('1' if x<12 and 9<r[x]<31 else '0' for x in range(12))+'0000',2)]
    o+=arr('ball',np.array(b[::1])[0::1]) if 0 else arr('ball',[b[i*2] for i in range(12)])
    cd=[]; cu=[]
    dark={10:0x013,18:0x012,37:0x201,54:0x022,65:0x115,78:0xfed,93:0x001}
    for i,(a,c,s) in enumerate(CUES):
        cd+=caption(s); k=max(q for q in dark if q<=a); bg=dark[k]; fg=0x311 if k==78 else 0xfff
        cu.append([a*96,c*96,i,96,216,fg,bg])
    o+=f'#define CAPH {CH}\n#define NCUE {len(cu)}\n'+arr('capdata',cd)+'static const Cue cues[]={'+','.join('{'+','.join(str(int(v)) for v in c)+'}' for c in cu)+'};\n'
    # solid objects: points on a surface. For symmetrical ones only one of each opposite pair is stored
    def torus(R,r,nu,nv):
        a,b=np.meshgrid(np.arange(nu)*2*np.pi/nu,(np.arange(nv)+.5)*2*np.pi/nv,indexing='ij'); return np.stack([(R+r*np.cos(b))*np.cos(a),(R+r*np.cos(b))*np.sin(a),r*np.sin(b)],-1).reshape(-1,3)
    def planet(n,r,rings):
        q=[]; m=n//2
        for i in range(m): z=1-(i+.5)/m; a=i*2.399963; q.append([r*(1-z*z)**.5*np.cos(a),r*(1-z*z)**.5*np.sin(a),r*z])
        for R,k in rings: q+=[[R*np.cos(i*2*np.pi/k),R*np.sin(i*2*np.pi/k),0] for i in range(k//2)]
        return np.array(q)
    RG=torus(51,11,33,6); T=torus(68,32,28,20); T=T[:len(T)//2]     # the other half of the ring is the opposite
    CL=[(T,1,2,3,1),(np.concatenate([RG-[26,0,0],RG[:,[0,2,1]]*[1,-1,1]+[26,0,0]]),0,3,2,2),(planet(320,50,[(76,72),(87,80),(98,88)]),1,3,2,1)]; o2=''; kk=[]
    for i,(p,tw,*r) in enumerate(CL):
        q=np.round(p/1.5).astype(int); k=np.abs(q).max(0); kk.append(k.max()); assert np.linalg.norm(p,axis=1).max()<118
        o+=arr(f'cloud{i}',q*4,'s16'); o2+=f'{{(const s16*)cloud{i},{len(q)},{tw},{{{k[0]},{k[1]},{k[2]}}},{r[0]},{r[1]},{r[2]}}},'; print('cloud',len(q)*(1+tw),k)
    o+=f'#define AXMAX {max(kk)}\ntypedef struct{{const s16*p;u16 n,twin,k[3];s16 ra,rb,rc;}}Cloud;\nstatic const Cloud clouds[]={{'+o2+'};\n'
    dr=[grad([0xfff,0x8df,0x5af,0xc8f],8),grad([0xff8,0xf84,0xf4a,0xa4f],8),grad([0x8ff,0x4f9,0xdf4,0xfd5],8),grad([0xfe4,0xfa2,0xf63,0xf48],8),grad([0xfff,0xfd8,0xf84,0xc56],8)]
    dr=[grad(c,16) for c in ([0xfff,0x8df,0x5af,0xc8f],[0xff8,0xf84,0xf4a,0xa4f],[0x8ff,0x4f9,0xdf4,0xfd5],[0xfe4,0xfa2,0xf63,0xf48],[0xfff,0xfd8,0xf84,0xc56])]
    db=[0x012,0x203,0x022,0x115,0x001]
    o+=arr('dotramp',[[v for c in g for v in (c,hexc(snap(lerp(rgb(c),rgb(db[i]),.55))))] for i,g in enumerate(dr)])
    o+=arr('dotbg',[0x012,0x203,0x022,0x115])
    def ages(bg,*c):                          # newest plane on top; overlaps flash brighter
        r=[bg]
        for i in range(1,16): k=[j for j in range(4) if i>>j&1]; r.append(c[k[0]])
        return r
    o+=arr('tunpal',[ages(0x201,0xfec,0xf84,0xc36,0x725),ages(0x012,0xeff,0x4cf,0x26c,0x147),ages(0x120,0xff9,0xad3,0x483,0x253)])
    def glass(bg,c):                          # four panes: each adds its own light
        r=[]
        for i in range(16):
            v=np.array(rgb(bg),float)
            for j in (3,2,1,0):
                if i>>j&1: v=v*(1-.62)+np.array(rgb(c[j]))*.62
            r.append(hexc(snap(v)))
        return r
    o+=arr('boardpal',[glass(0x022,(0xfe5,0x4cb,0x297,0x165)),glass(0xfeb,(0x124,0xe43,0xf95,0xfca)),glass(0x213,(0xfd9,0xf57,0xa3a,0x538)),glass(0x021,(0xffe,0x9e4,0x3a6,0x165))])
    o+='static const u16 sidestep[6]={0,0,0,341,256,205};\n'
    # bars
    prof=[1,1,2,3,3,4,5,6,7,7,7,6,6,5,5,4,4,4,3,3,3,3,2,2,2,2,2,1,1,1,1,1,1]
    kb=[]
    for s in range(16):
        v=np.zeros(48,int); v[s:s+33]=prof; w=lambda b:[int(''.join(map(str,b[i:i+16])),2) for i in (0,16,32)]
        kb+=w((v==0).astype(int)); 
        for p in range(3): kb+=w((v>>p)&1)
        kb+=[0]*4
    o+=arr('kefbars',kb)
    x=np.arange(768)*2*np.pi/512; f4=[np.sin(x),np.sin(2*x)*.65+np.sin(3*x+1)*.35,np.sin(x+.7)*.7+np.sin(4*x)*.3,np.sin(5*x)*.4+np.sin(2*x+2)*.6]
    
    i4=np.arange(768); st=(i4%4)*2*np.pi/4; w=2*np.pi/512       # four strands, woven line by line
    f4=[np.sin(2*w*i4+st),np.sin(3*w*i4+st)*.7+np.sin(w*i4-st)*.3,np.sin(2*w*i4+st)*.6+np.sin(4*w*i4+st*2)*.4,np.sin(w*i4+st)*.55+np.sin(3*w*i4-st)*.45]
    o+=arr('kefsin',[12*np.round(98+98*k/np.abs(k).max()) for k in f4],'s16')
    g4=[np.sin(w*i4),np.sin(2*w*i4),np.sin(w*i4)*.6+np.sin(3*w*i4)*.4,np.sin(2*w*i4)*.5+np.sin(w*i4)*.5]
    o+=arr('kefsw',[12*np.round(44+44*k/np.abs(k).max()) for k in g4],'s16')
    ks=[[0xfa4,0xf46,0xc3c,0x73e],[0x4fe,0x4af,0x65f,0xc5f],[0xff6,0x9e4,0x3c8,0x3be],[0xfff,0xfc8,0xf75,0xd37]]
    kp=[]
    for g in ks:
        r=[]
        for y,c in enumerate(grad(g,64)):
            c=np.array(rgb(c),float); r+=[hexc(snap(c*a+255*b)) for a,b in ((.12,0),(.4,0),(.58,0),(.76,0),(.95,0),(.7,.3),(.25,.75))]
        kp.append(r)
    o+=arr('kefpal',kp)+arr('kefbg',[[0x204,0x305,0x416],[0x013,0x024,0x135],[0x021,0x032,0x143],[0x302,0x413,0x523]])
    o+=arr('bristle',[0x1111*(1<<((i//2)%4)) if i%32<16 else 0x0101*(1<<((i//4)%8)) for i in range(64)])
    o+=arr('layercol',[[0xfd4,0xf83,0xe44,0xfb5,0xfec],[0xfff,0x4cd,0x28b,0x9ee,0xfd6],[0xfb7,0xf58,0xa4b,0xfde,0x76d],[0x222,0xe32,0x444,0xf73,0x911]])+arr('layerbg',[0x133,0x015,0x214,0xfeb])
    # icosidodecahedron: 12 pentagons, 20 triangles, 60 edges, each between a pentagon and a triangle
    from scipy.spatial import ConvexHull
    p=(1+5**.5)/2; V=[]
    for s in (1,-1): V+=[(0,0,s*p),(s*p,0,0),(0,s*p,0)]
    for a in (1,-1):
        for b in (1,-1):
            for c in (1,-1): w=(a*.5,b*p/2,c*p*p/2); V+=[w,(w[1],w[2],w[0]),(w[2],w[0],w[1])]
    V=np.array(V); half=[]; 
    for v in V:
        if not any(np.allclose(v,-h) for h in half): half.append(v)
    V=np.array(half+[-h for h in half]); hull=ConvexHull(V); fs={}
    for e,sx in zip(hull.equations,hull.simplices): fs.setdefault(tuple(np.round(e[:3],3)+0.0),set()).update(sx)
    F=[]
    for n_,vs in fs.items():
        n_=np.array(n_); vs=list(vs); c=V[vs].mean(0); a0=V[vs[0]]-c; b0=np.cross(n_,a0); vs.sort(key=lambda i:math.atan2((V[i]-c)@b0,(V[i]-c)@a0)); F.append(vs)
    F.sort(key=lambda f:-len(f)); assert [len(f) for f in F].count(5)==12 and len(F)==32 and len(half)==15
    E={}
    for i,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]): E.setdefault((min(a,b),max(a,b)),[]).append(i)
    assert len(E)==60 and all(a<12<=b for a,b in E.values())
    o+=arr('gvert',np.round(V[:15]/p*112),'s16')+arr('gface',[f[:3] for f in F],'u8')+arr('gedge',[[*e,*f] for e,f in E.items()],'u8')
    gs=[]
    # per band: background, tri/tri, pent over tri, tri over pent, pent over pent
    for bgs,A,B_ in (((0x03a,0x027),0x9df,0xf83),((0x215,0x103),0xfb9,0xf36),((0x044,0x022),0xdfb,0x3bb),((0x431,0x210),0xfd6,0xe42),((0x117,0x005),0xfae,0x74f)):
        r=[]
        for y in range(32):
            l=1.12-.75*y/31; bg=np.array(lerp(rgb(bgs[0]),rgb(bgs[1]),y/31)); a=np.array(rgb(A))*l; b=np.array(rgb(B_))*l
            r+=[hexc(snap(np.clip(v,0,255))) for v in (bg,bg*.3+a*.62,b*.95+a*.1,bg*.25+a*.35+b*.38,b*.75+80*l)]
        gs.append(r)
    o+=arr('glasspal',gs)
    lt=[]; y=np.arange(192)
    for f in (y/191,np.abs(y-95.5)/95.5,(1-np.cos(2*np.pi*y/96))/2):
        for a in range(24): lt.append(np.minimum(np.round(f*a),22)*16)
    o+=arr('lagtab',lt)
    o+=arr('tdim',[[48,48,48],[48,48,48],[27,76,27],[59,59,18],[22,80,36],[48,48,48],[48,48,48]],'s16')
    o+=arr('tspin',[[4,5,2],[5,7,3],[2,9,3],[7,3,7],[3,10,3],[5,7,3]],'s16')
    o+=arr('timepal',[[0xfeb,0x600,0xf42,0x203,0xe84,0x013,0x37a],[0xfeb,0x600,0xf42,0x203,0xe84,0x013,0x37a],[0xfd6,0x413,0xe37,0x223,0x68c,0x620,0xfff],[0xaed,0x036,0x07b,0x413,0xf57,0x222,0xffc],[0xf87,0x202,0x747,0x511,0xfeb,0x013,0x26a],[0xfeb,0x600,0xf42,0x203,0xe84,0x013,0x37a]])
    e=[]
    for i in range(8):
        for k in range(3):
            if not i>>k&1: a,b=[q for q in range(3) if q!=k]; e.append([i,i|1<<k,a,i>>a&1,b,i>>b&1])
    o+=arr('tedge',e,'u8')+arr('dbgbar',[0,4,8,10,18,26,29,37,43,46,54,62,65,75,78,90,200])
    o+='#include "song.h"\n'
    (H/'src/tables.h').write_text(o)
if __name__=='__main__':
    cache=DATA/'art.json'
    if '--art' in sys.argv or not cache.exists():
        with ProcessPoolExecutor(7) as ex:
            a=[ex.submit(picture,i) for i in range(6)]+[ex.submit(logo,0),ex.submit(latent,0)]; w=ex.submit(walker); pics=[x.result() for x in a]; walk=w.result()
        cache.write_text(json.dumps([pics,walk],default=int))
    pics,walk=json.loads(cache.read_text()); tables(pics,walk)
    files=[('snd0','snd0'),('snd1','snd1'),('walker','walker')]+[(f'pic{i}',f'pic{i}') for i in range(6)]+[('logo','logo'),('latent','latent')]
    (H/'disk.json').write_text(json.dumps({'main_pack':'lz','opt':'-O2','files':[{'name':a,'path':f'data/{b}.bin','pack':False} for a,b in files]},indent=1))
    print({f.name:f.stat().st_size for f in DATA.glob('*.bin')})
