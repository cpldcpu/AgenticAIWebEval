# pictures -> tone numbers: 0-15 steel, 17-23 light. half of the heads, a quarter of the hall, the whole logo
import numpy as np,os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))
def tones(a,gain=1.05,lum0=215):
    r,g,b=a[...,0],a[...,1],a[...,2]; hot=((r>b*1.15+12)&(r>46))|(r>238); lum=a@[.3,.59,.11]
    c=np.clip(np.round((lum/lum0)**.75*15),0,15); h=np.clip(np.round((r/255*.6+g/255*.4)**1.1*7*gain),1,7)
    return np.where(hot,16+h,c).astype('u1')
def load(n,w,h,box=None): im=Image.open(f'{D}/art/{n}.png').convert('RGB'); im=im.crop(box) if box else im; return np.asarray(im.resize((w,h),Image.LANCZOS)).astype(float)
def clean(i):                                               # single stray points take the tone of their neighbours
    p=np.pad(i.astype(int),1,mode='edge'); n=np.stack([p[1:-1,:-2],p[1:-1,2:],p[:-2,1:-1],p[2:,1:-1]]); lo,hi=n.min(0),n.max(0); return np.clip(i,lo,hi).astype('u1')
head=tones(load('head',320,256))[:,:160]; burst=tones(load('burst',320,256))[:,:160]
hall=tones(load('hall',320,256))[:128,:160]
import sys
lg=np.asarray(Image.open(D+'/art/logo.png').convert('RGB')).max(-1)>40; ys,xs=np.where(lg); logo=tones(load('logo',320,82,(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)))
pics=dict(head=head,burst=burst,hall=hall,logo=logo)
if __name__=='__main__':
    for n,i in pics.items(): i.tofile(f'{D}/../check/{n}.raw'); print(n,i.shape)
    cool=np.array([[0,0,0],[8,10,26],[34,40,84],[98,112,176],[214,226,255]],float); hot=np.array([[0,0,0],[90,20,4],[235,80,8],[255,170,40],[255,250,210]],float)
    pal=np.array([[np.interp(k/15*4,range(5),cool[:,c]) for c in range(3)] for k in range(16)]+[[np.interp(k/7*4,range(5),hot[:,c]) for c in range(3)] for k in range(8)]).astype('u1')
    S=Image.new('RGB',(960,512)); m=lambda i: np.concatenate([i,i[:,::-1]],1)
    S.paste(Image.fromarray(pal[m(head)]),(0,0)); S.paste(Image.fromarray(pal[m(burst)]),(320,0)); S.paste(Image.fromarray(pal[np.concatenate([m(hall),m(hall)[::-1]])]),(640,0)); S.paste(Image.fromarray(pal[logo]),(0,300)); S.save(D+'/../check/pics.png')
