"""How a face of 48 x 48 values looks on the C64: multicolour, every value 2 x 4 dots (4 x 4 square pixels), ordered dither, 4 or 5 colours."""
import numpy as np
PAL=np.array([[0,0,0],[255,255,255],[136,57,50],[103,182,189],[139,63,150],[85,160,73],[64,49,141],[191,206,114],[139,84,41],[87,66,0],[184,105,98],[80,80,80],[120,120,120],[148,224,137],[120,105,196],[159,159,159]],np.uint8)
LUM=PAL@np.array([.299,.587,.114])
B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])       # 4x4 Bayer; dots are twice as wide as high
RAMPS={'sepia4':[0,9,10,7],'sepia5':[0,9,8,10,7],'sepia6':[0,9,8,10,15,1],'grey4':[0,11,15,1],'grey5':[0,11,12,15,1],'blue4':[0,6,14,1]}
def show(v,ramp='sepia4',smooth=True,scale=1):
    """v: 48x48 in 0..1 -> picture 192 x 192 square pixels"""
    import cv2
    r=RAMPS[ramp] if isinstance(ramp,str) else ramp; v=np.clip(v,0,1).astype(np.float32); h,w=v.shape
    V=cv2.resize(v,(w*2,h*4),interpolation=cv2.INTER_LINEAR if smooth else cv2.INTER_NEAREST)
    L=np.sort(LUM[r])/LUM[r].max(); L=L**1.0; x=np.interp(V,L,np.arange(len(r)))
    t=(np.tile(B,(h,w//2))[:h*4,:w*2]+.5)/16; i=np.clip(np.floor(x+t),0,len(r)-1).astype(int)
    p=PAL[np.array(r)][i].repeat(2,1); return p.repeat(scale,0).repeat(scale,1) if scale>1 else p
def prep(a):
    """64x64 RGB uint8 -> 48x48 brightness 0..1, tight crop, background faded to black"""
    import cv2
    g=(a.astype(np.float32)@np.array([.299,.587,.114],np.float32))/255; y,x=np.mgrid[0:64,0:64]+.5
    m=((x-32)/23)**2+((y-34)/31)**2; m=np.clip((1.18-m)/.40,0,1)**.8
    o=np.stack([cv2.resize((g[i]*m)[5:64,3:61],(48,48),interpolation=cv2.INTER_AREA) for i in range(len(g))]); return o.astype(np.float32)
