# Everything drawn or composed for POTTER -> src/data.h: shading curves, shapes, glazes, the pressed tiles, the score.
import numpy as np, os
from PIL import Image, ImageDraw
here=os.path.dirname(os.path.abspath(__file__)); o=open(os.path.join(here,'src','data.h'),'w')
def tab(n,t,a): o.write(f'static const {t} {n}[]={{'+','.join(str(int(round(float(v)))) for v in a)+'};\n')

# ---- one strip of clay: position 0..255 across the pot
x=(np.arange(256)-127.5)/128; n=np.sqrt(1-x*x)
d=np.clip(-.62*x+.62*n,0,None)+.32*np.clip(.95*x-.1,0,1)**2; s=np.clip(-.45*x+.9*n,0,1)**40*.35
tab('angle','u8',np.arcsin(x)/(2*np.pi)*6*256%256)       # six repeats round the pot
tab('light','u8',np.clip((.05+d*.8+s)*200,0,240)); tab('grain','u8',d*.075*200*4)
t=np.arange(256)/256*2*np.pi
tab('groove','s8',32*sum(a*np.sin(k*t+p) for k,a,p in [(1,.35,.3),(2,.5,1),(3,.4,2.2),(5,.35,4),(8,.25,.7),(13,.2,3)]))
# glaze: a window mirrored on the left, a door on the right, a bright edge
g=.12+.55*np.clip(-.5*x+.6*n,0,1)**1.3+.28*np.clip((np.abs(x)-.8)/.2,0,1)**2
w=1/(1+np.exp(-(x+.62)/.018))-1/(1+np.exp(-(x+.40)/.018)); g+=.5*w
g+=.22*(1/(1+np.exp(-(x-.52)/.02))-1/(1+np.exp(-(x-.62)/.02)))
tab('gloss','u8',np.clip(g*120,8,119))
tab('hollow','u8',np.clip(14+62*np.clip(.55*x+.45*n,0,1)**1.2,8,88))    # the inside: lit on the right

# ---- shapes: twelve points (height in lines from the table, half width) with slopes, from dense curves
def smooth(pts,k=3):
    y=np.arange(0,pts[0][0]+.5); p=np.array(sorted(pts),float); a=np.interp(y,p[:,0],p[:,1])
    r=int(k*2); ker=np.exp(-(np.arange(-r,r+1)/k)**2); return y,np.convolve(np.pad(a,r,mode='edge'),ker/ker.sum(),'valid')
def fit(y,a,N=12):
    m=np.gradient(a); L=len(y); idx=sorted(set(np.linspace(0,L-1,60).round().astype(int))); K=len(idx); err=np.full((K,K),1e9)
    for i in range(K):
        for j in range(i+1,K):
            p,q=idx[i],idx[j]; h=q-p; u=np.arange(h+1)/h
            c=(2*u**3-3*u**2+1)*a[p]+(u**3-2*u*u+u)*h*m[p]+(3*u*u-2*u**3)*a[q]+(u**3-u*u)*h*m[q]; err[i,j]=((c-a[p:q+1])**2).sum()
    D=np.full((N,K),1e18); B=np.zeros((N,K),int); D[0,0]=0
    for k in range(1,N):
        for j in range(1,K):
            v=D[k-1,:j]+err[:j,j]; B[k,j]=v.argmin(); D[k,j]=v.min()
    r=[K-1]
    for k in range(N-1,0,-1): r.append(B[k,r[-1]])
    r=[idx[i] for i in r]                                   # top first
    print('  fit error',round((D[N-1,K-1]/L)**.5,2)); return [(y[i],a[i],m[i]) for i in r]
S={}
S['lump']=([(70,2),(69,18),(66,34),(58,52),(44,66),(28,74),(10,74),(0,70)],3,0)
S['cone']=([(150,2),(148,12),(120,17),(80,26),(40,44),(14,66),(0,72)],4,0)
S['cylinder']=([(150,58),(145,58),(140,54),(20,54),(8,58),(0,58)],3,256)
S['vase']=([(174,56),(170,55),(160,38),(148,36),(125,66),(95,86),(65,82),(30,50),(10,40),(4,48),(0,48)],5,256)
S['bowl']=([(112,130),(108,129),(90,122),(60,104),(30,70),(16,40),(12,34),(3,38),(0,40)],3,256)
S['bottle']=([(180,24),(176,24),(171,16),(125,15),(112,20),(96,50),(75,66),(40,68),(12,58),(0,50)],5,256)
S['jar']=([(150,70),(145,70),(138,58),(130,60),(112,92),(80,104),(45,94),(14,62),(0,56)],5,256)
S['amphora']=([(178,36),(173,36),(166,24),(140,22),(124,60),(108,82),(85,80),(50,48),(24,22),(14,20),(5,44),(0,46)],4,256)
S['gourd']=([(176,30),(170,29),(158,20),(142,38),(122,48),(104,36),(94,34),(74,66),(46,82),(20,68),(0,44)],5,256)
S['queen']=([(182,1),(180,8),(175,9),(172,5),(168,22),(162,26),(148,14),(142,14),(139,30),(135,30),(131,16),(80,17),(40,30),(24,46),(18,46),(15,58),(3,62),(0,60)],1.4,0)
S['bell']=([(150,1),(149,12),(143,14),(137,7),(132,10),(126,38),(112,52),(80,60),(40,72),(16,92),(5,106),(0,104)],3,0)
S['top']=([(140,1),(138,5),(108,6),(102,14),(90,60),(76,98),(68,100),(54,70),(28,24),(6,5),(0,2)],3,0)
S['plate']=([(12,110),(10,110),(5,80),(2,50),(0,46)],1.5,256)
S['ufo']=([(120,1),(118,20),(108,34),(96,40),(90,70),(76,132),(70,132),(58,80),(48,40),(20,14),(6,30),(0,34)],2.5,0)
# two faces: the vase is what is left between them (half width = distance of the profile from the middle)
def face(o_): return ([(198,92),(188,84),(172,71),(152,66),(142,67),(133,74),(127,73),(112,55),(98,38),(94,40),(90,56),(84,57),(80,48),(75,46-o_*.2),(70+o_*.5,54+o_),(66-o_*.8,55+o_),(60-o_*.9,49),(54-o_*.9,52),(48-o_,63),(38-o_,52),(28-o_*.6,56),(18,84),(8,98),(0,104)],1.6,0)
S['face']=face(0); S['talk']=face(6); q=face(2); S['kiss']=([(y,max(1,w-37)) for y,w in q[0]],q[1],0)
names=list(S); data=[]
for k in names:
    print(k); p,q,r=S[k]; y,a=smooth(p,q); assert a.max()<148; 
    a=np.maximum(a,1)
    if r==0 and p[0][1]<4: a[-1]=1
    for (yy,ww,mm) in fit(y,a): data+=[yy*32,ww*128,-mm*256]
tab('shape','s16',data); tab('opening','u16',[S[k][2] for k in names])
o.write('enum{'+','.join('S_'+k.upper() for k in names)+'};\n')

# ---- glazes: five colours from dark to light
G=dict(clay=['150c08','5a3624','a5714f','dca27a','ffdcb8'],wet=['0c0706','3c2218','7c5038','bd8a66','fff0dc'],glow=['3a0500','a01c00','f05a04','ffb030','fff8c8'],
 white=['1a2030','66738c','b4bccb','e8ebf0','ffffff'],cobalt=['02041a','0a1a66','1c3fb4','5a8cf0','ffffff'],jade=['02140e','0c4a34','2a8a62','86d0a4','f4fff4'],
 gold=['1a0a00','6a3c04','c08414','f4cc50','fffbe0'],black=['020204','0c0c14','1e2030','4c5470','ffffff'],red=['160002','660810','b81c1c','f06a48','fff0e0'],
 chrome=['04060c','2a3a58','8c9cb4','d8e0ea','ffffff'],dark=['050304','0b0708','130d0e','1c1314','2a1e1e'],bronze=['0c0a04','3c2c12','8a6428','d0a458','fff4c8'],copper=['0c0402','4c1c10','b0563a','eca07c','fff0e4'],night=['000000','000000','000000','000000','000000'])
tab('ramps','u8',[int(c[i:i+2],16) for k in G for c in G[k] for i in (0,2,4)]); o.write('enum{'+','.join('G_'+k.upper() for k in G)+'};\n')
# rooms: wall above, wall below, table back, table front
R=dict(room=['3a302e','181216','5a4030','0c0806'],kiln=['3a0c02','6a1a04','8a3008','200400'],cool=['26323c','0e1420','3a4a58','06080c'],mint=['4a5a50','202c2a','5a6a58','0c100e'],
 paper=['f0d8b0','f6e4c4','f6e4c4','f0d8b0'],plum=['30203a','120c1a','4a304c','0a060e'],dawn=['2c3a5a','8a6a68','6a5048','100a0a'],off=['000000','000000','000000','000000'])
tab('rooms','u8',[int(c[i:i+2],16) for k in R for c in R[k] for i in (0,2,4)]); o.write('enum{'+','.join('R_'+k.upper() for k in R)+'};\n')

# ---- letters as strokes on a 6 x 10 grid, pressed into tiles of 304 x 130
def arc(cx,cy,rx,ry,a,b,k=14): return [(cx+rx*np.cos(t),cy+ry*np.sin(t)) for t in np.radians(np.linspace(a,b,k))]
F={'L':[[(0,0),(0,10),(5.2,10)]],'A':[[(0,10),(3,0),(6,10)],[(1.3,6.8),(4.7,6.8)]],'T':[[(0,0),(6,0)],[(3,0),(3,10)]],'E':[[(5.4,0),(0,0),(0,10),(5.4,10)],[(0,4.9),(4.6,4.9)]],
 'N':[[(0,10),(0,0),(5.8,10),(5.8,0)]],'P':[[(0,10),(0,0),(2.8,0)]+arc(2.8,2.8,2.8,2.8,-90,90)+[(0,5.6)]],'R':[[(0,10),(0,0),(2.8,0)]+arc(2.8,2.7,2.7,2.7,-90,90)+[(0,5.4)],[(2.6,5.4),(5.8,10)]],
 'O':[arc(3,5,3,5,0,360,30)],'C':[arc(3.2,5,3.2,5,-48,-312,24)],'D':[[(0,0),(2,0)]+arc(2,5,4,5,-90,90)+[(0,10),(0,0)]],'U':[[(0,0),(0,7)]+arc(3,7,3,3,180,0)+[(6,0)]],
 'S':[arc(3,2.6,2.8,2.6,-30,-250,16)+arc(3,7.5,3,2.5,-80,150,16)],'M':[[(0,10),(0,0),(3.4,6),(6.8,0),(6.8,10)]],'I':[[(1,0),(1,10)]],'1':[[(.4,2),(2.4,0),(2.4,10)]],'2':[arc(3,2.8,2.8,2.8,-170,40,14)+[(0,10),(5.8,10)]],'0':[arc(3,5,3,5,0,360,30)],'5':[[(5,0),(.8,0),(.3,4.4)]+arc(2.6,6.8,2.8,3.2,-125,140,16)],
 '6':[[(4.6,0),(1.0,4.6)]+arc(3,6.9,2.9,3.1,-150,210,24)],'.':[[(.6,9.8),(.7,9.8)]],'Y':[[(0,0),(3,5),(6,0)],[(3,5),(3,10)]],'G':[arc(3.2,5,3.2,5,-48,-312,24)+[(5.6,6),(3.6,6)]],'H':[[(0,0),(0,10)],[(6,0),(6,10)],[(0,5),(6,5)]],
 'V':[[(0,0),(3,10),(6,0)]],'W':[[(0,0),(1.8,10),(3.6,3),(5.4,10),(7.2,0)]],'B':[[(0,0),(0,10),(2.8,10)]+arc(2.8,7.4,2.8,2.6,90,-90)+arc(2.6,2.4,2.4,2.4,90,-90)+[(0,0)]],'K':[[(0,0),(0,10)],[(5.6,0),(0,5.6)],[(2,4),(5.8,10)]]}
WID={'I':2,'1':3,'.':1.2,'M':6.8,'W':7.2,'L':5.2,'E':5.4}
Q=6; TW,TH=304,130
def text(dr,s,cy,h,th,gap=2.2,cx=TW/2,wild=0):
    k=h/10; adv=[(WID.get(c,6)+gap if c!=' ' else 4) for c in s]; X=cx-(sum(adv)-gap)*k/2
    for i,c in enumerate(s):
        if c!=' ':
            tilt=[-.04,.03,-.02,.045,-.03,.02][i%6]*wild; up=[1,-1.4,.8,-.6,1.2,-1][i%6]*wild
            for st in F[c]:
                p=[((X+(a+(b-5)*tilt)*k)*Q,(cy+(b-5)*k+up)*Q) for a,b in st]; dr.line(p,fill=255,width=int(th*Q),joint='curve')
                for a,b in p: dr.ellipse((a-th*Q/2,b-th*Q/2,a+th*Q/2,b+th*Q/2),fill=255)
        X+=adv[i]*k
tiles=[]
def tile(f):
    im=Image.new('L',(TW*Q,TH*Q)); f(ImageDraw.Draw(im)); a=np.array(im.resize((TW,TH),Image.LANCZOS))>127; tiles.append(np.packbits(a,axis=1)); return a
def logo(dr):
    text(dr,'LATENT',58,50,12,3.4,wild=1); y=112*Q
    dr.line([(px*Q,y+3*Q*np.sin(px/9)) for px in range(36,270)],fill=255,width=3*Q)                        # a thumb nail's wave
def name(dr): text(dr,'POTTER',50,50,9,3,wild=.6); text(dr,'THE POTS ARE NEVER DRAWN',102,13,2.4,2.4)
def ende(dr): text(dr,'CODE ART MUSIC',26,15,2.8,2.8); text(dr,'CLAUDE OPUS 5.6',61,24,4.4,2.6); text(dr,'IN CLAUDE CODE',98,15,2.8,2.8)
prev=np.concatenate([tile(logo),tile(name),tile(ende)]); os.makedirs(os.path.join(here,'art'),exist_ok=True)
Image.fromarray((prev*255).astype('u1')).save(os.path.join(here,'art','tiles.png'))
tab('tiles','u8',np.concatenate(tiles).ravel())

u=np.arange(48)/47; tab('ease','s16',256*(1-np.exp(-5.2*u)*np.cos(6.6*u))*(1+.004*u)); tab('ramp_soft','s16',256*(u*u*(3-2*u)))
exec(open(os.path.join(here,'score.py')).read())
