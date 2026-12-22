"""The canyon map (128 x 128, wrapping): height 0..63 and one of 64 colours, the haze, the sky. python canyon.py shows it as the demo draws it"""
import numpy as np
from scipy import ndimage as ni
STEPS=20; RAYZ=np.round(16*5.2*1.157**np.arange(STEPS)).astype(int); CAM=38; ZOOM=1150; HORIZON=25; FOGS=7
def bend(y): return np.sin(y*2*np.pi/128)*15+np.sin(y*4*np.pi/128+1)*6
BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
def canyon():
    rng=np.random.default_rng(11); n=128; f=np.fft.fftfreq(n)*n; k=np.hypot(*np.meshgrid(f,f)); k[0,0]=1
    def noise(p,lo=0): s=np.fft.ifft2(np.fft.fft2(rng.normal(size=(n,n)))*(k>lo)/k**p).real; return s/np.abs(s).max()
    yy,xx=np.mgrid[:n,:n]; d=np.abs((xx-64-bend(yy)+64)%n-64)+noise(1.7,3)*8
    big=noise(2.1); fine=noise(1.3,8)
    wall=np.clip((d-10)/17,0,1); h=wall*(.74+.5*big)+.05*fine*wall
    st=(np.floor(h*4)+np.clip((h*4%1)*3-1,0,1))/4; h=np.clip(.25*h+.75*st,0,1); H=np.round(h*63).astype(int)      # terraces
    G=ni.gaussian_filter(H.astype(float),.8,mode='wrap'); gx=np.roll(G,-1,1)-np.roll(G,1,1); gy=np.roll(G,-1,0)-np.roll(G,1,0)
    l=np.clip(.50+gx*.030-gy*.012+fine*.30,0,.999); s=(l*8).astype(int)                      # the sun stands low on the right
    flat=np.hypot(gx,gy)<3.2; m=np.where(H//5%3==0,3,np.where(H//5%3==1,2,4))                  # strata
    m[flat&(H>34)]=5; m[(H<9)&(d>4.6)]=1; river=d<4.2; m[river]=0; s[river]=np.clip(3+(noise(.6,14)*9),0,7)[river].astype(int)
    H[river]=0; return H,m*8+s
RAMPS=[((0,50,130),(110,230,255)),((26,64,10),(150,220,40)),((70,14,22),(255,140,50)),((88,26,30),(255,176,84)),((52,10,30),(226,96,48)),((40,60,14),(210,220,70))]
HAZE=np.array([232,120,96.])
def colours():
    a=np.zeros((FOGS,64,3))
    for m,(p,q) in enumerate(RAMPS):
        for s in range(8):
            t=(s/7)**1.1; c=np.array(p)*(1-t)+np.array(q)*t
            for g in range(FOGS): w=(g/(FOGS-1))**1.8*(.8 if m else .3); a[g,m*8+s]=c*(1-w)+HAZE*w
    q=np.clip(np.floor(a/17+.5),0,15).astype(int); return q[...,0]<<8|q[...,1]<<4|q[...,2]
def sky():
    y,x=np.mgrid[:64,:80].astype(float); t=np.clip(y/30,0,1)[...,None]
    a=np.array([44,20,92.])*(1-t)**1.6+np.array([190,52,110.])*(4*t*(1-t))*.55+np.array([255,150,84.])*t**1.7
    r=np.hypot(x-55,(y-17)*1.0); a+=np.array([255,190,90.])*(np.exp(-r/9)*.55)[...,None]; a=np.where((r<6.2)[...,None],np.array([255,236,150.]),a)
    for cy,cx,w in ((7,20,17),(11,62,20),(14,30,13),(20,12,15)): c=np.exp(-((x-cx)/w)**2-((y-cy)/1.1)**2); a=a*(1-.55*c[...,None])+np.array([255,120,120.])*.55*c[...,None]
    q=np.clip(np.floor(a/17+BAY[y.astype(int)%4,x.astype(int)%4][...,None]),0,15).astype(int); return q[...,0]<<8|q[...,1]<<4|q[...,2]
def rgb(q): return np.stack([(q>>8)*17,(q>>4&15)*17,(q&15)*17],-1).astype(np.uint8)
if __name__=='__main__':
    from PIL import Image
    H,c=canyon(); P=colours(); S=sky(); out=[]; plots=[]; px=0
    for v in (0,20,45,64,85,110):
        u=int(64+bend(v+14)); im=S.copy(); cnt=0
        for r in range(80):
            y=64
            for i,z in enumerate(RAYZ):
                a=(v+(z>>4))&127; b=(u+((z*(r*2-79)*9+8192)>>14))&127; s=min(64,max(0,HORIZON+int((CAM-H[a,b])*ZOOM/z/2)))
                if s<y: im[s:y,r]=P[i*FOGS//STEPS,c[a,b]]; cnt+=1; px+=y-s; y=s
        out.append(rgb(im)); plots.append(cnt/80)
    print('plots a column',plots,'pixels a picture',px/6,'far',RAYZ[-1]>>4); Image.fromarray(np.vstack([np.hstack(out[:3]),np.hstack(out[3:])])).resize((1440,768),0).save('art/canyon_view.png')
