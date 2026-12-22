"""Convert the three paintings to planar HAM6. Predict each new pixel from the actual latched RGB."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import random
root=Path(__file__).parent
def planes(a,n):
    return b''.join(np.packbits((a>>i)&1,axis=1).tobytes() for i in range(n))
def ham(name):
    im=Image.open(root/f'art/{name}.png').convert('RGB').resize((336,288),Image.Resampling.LANCZOS)
    pal=np.array(im.quantize(15).getpalette()[:45],int).reshape(15,3)
    pal=np.vstack(([0,0,0],(pal+8)//17))
    pix=np.array(im,dtype=int)
    data=np.zeros((288,336),np.uint8)
    last=np.zeros((288,3),int)
    preview=np.zeros_like(pix)
    for x in range(336):
        col=pix[:,x]
        options=np.empty((288,19,3),int)
        options[:,:16]=pal
        options[:,16:]=last[:,None]
        for j,k in enumerate([2,0,1]):
            options[:,16+j,k]=(col[:,k]+8)//17
        err=options*17-col[:,None]
        cost=(err**2 @ [3,4,2])
        if x<=16:cost[:,16:]=999999
        choice=cost.argmin(1)
        last=options[np.arange(288),choice]
        data[:,x]=choice
        for j,k in enumerate([2,0,1]):
            mask=choice==16+j
            data[mask,x]=(j+1)*16+last[mask,k]
        preview[:,x]=last*17
    raw=(pal @ [256,16,1]).astype('>u2').tobytes()+planes(data,6)
    packed=lz(raw)
    print(name,len(raw),'->',len(packed))
    (root/f'data/{name}.bin').write_bytes(packed)
    Image.fromarray(preview.astype('uint8')).save(root/f'art/{name}_ham.png')
def reef():
    random.seed(421)
    raw=b''
    for layer in (0,1):
        a=Image.new('L',(336,512))
        d=ImageDraw.Draw(a)
        for i in range(400):
            x=random.randrange(336); y=random.randrange(512)
            d.point((x,y),random.choice([1,1,2]))
        def coral(x,y,ang,r,level):
            xx=x+r*np.cos(ang); yy=y+r*np.sin(ang)
            for dy in [-512,0,512]:
                d.line((x,y+dy,xx,yy+dy),3 if level>3 else 2,max(1,level-1))
                if not level:d.ellipse((xx-1,yy+dy-1,xx+1,yy+dy+1),1)
            if level:
                for s in [-1,1]:coral(xx,yy,ang+s*random.uniform(.13,.74),r*.74,level-1)
        for side in [0,1]:
            edge=336*side
            reach=(75,24)[layer]
            for i in range(13):
                coral(edge,random.randint(0,511),random.uniform(-1.5,-.4)-side*1.25,random.uniform(12,reach*.55+7),5)
            for y in range(512):
                w=reach*(.52+.2*np.sin(y*np.pi/64)+.22*np.sin(y*np.pi/32)+random.random()*.06)
                d.line((edge,y,edge+w*(1-side*2),y),3)
        raw+=planes(np.array(a),2)
    (root/'data/reef.bin').write_bytes(raw)
def lz(raw):
    # A tag under 128 copies 1..128 literals. Otherwise 4..131 bytes from a big endian distance.
    from collections import defaultdict,deque
    index=defaultdict(lambda:deque(maxlen=32))
    result=bytearray()
    def flush(a,b):
        for i in range(a,b,128):
            s=raw[i:min(i+128,b)]
            result.append(len(s)-1)
            result.extend(s)
    i=start=0
    while i<len(raw):
        best=3
        for pos in reversed(index[raw[i:i+4]]):
            if i-pos>65535:break
            n=4
            while n<131 and i+n<len(raw) and raw[i+n]==raw[pos+n]:n+=1
            if n>best:best,dist=n,i-pos
            if n==131:break
        if best>3:
            flush(start,i)
            result.append(best+124)
            result.extend(dist.to_bytes(2,'big'))
            start=i+best
        else:best=1
        for j in range(i,i+best):index[raw[j:j+4]].append(j)
        i+=best
    flush(start,i)
    return result

if __name__=='__main__':
    for name in ['surface','city','whale']:ham(name)
    reef()

