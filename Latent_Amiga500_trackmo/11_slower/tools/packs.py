"""How the stored pictures pack: error diffusion against ordered dithers, LZ4-style and zlib, line order against plane order"""
import sys, os, zlib, subprocess, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../source'); import journey, zoom
from multiprocessing import Pool
from PIL import Image
R=zoom.R; W=np.array([.6,1.,.45]); pal=np.load(H+'/../source/data/zoom.npz')['pal']
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.; B2=np.array([[0,2],[3,1]])/4.
def ordered(im,pal,M):
    """two colours a pixel: the pair and ratio nearest to the wanted colour, not too far from each other"""
    P=pal*17.; n=len(M); pr=[(a,b,k) for a in range(32) for b in range(32) for k in range(n*n//2+1) if (a!=b or k==0) and (((P[a]-P[b])**2)*W).sum()<70**2]
    pr=np.array(pr); mix=P[pr[:,0]]+(P[pr[:,1]]-P[pr[:,0]])*(pr[:,2]/(n*n))[:,None]; pen=(((P[pr[:,0]]-P[pr[:,1]])**2)*W).sum(1)*.02
    o=np.zeros(im.shape[:2],np.uint8)
    for y in range(im.shape[0]):
        j=((((im[y][:,None]-mix)**2)*W).sum(2)+pen).argmin(1); t=M[y%n][np.arange(im.shape[1])%n]; o[y]=np.where(t<pr[j,2]/(n*n),pr[j,1],pr[j,0])
    return o
def lz(b,t):
    p=os.path.join(os.environ['TEMP'],'pk_%s'%t); open(p,'wb').write(b); subprocess.run([sys.executable,H+'/../../tools/lzmain.py',p,p+'.lz'],check=True,capture_output=True); return os.path.getsize(p+'.lz')
def job(i):
    im=journey.view(1.355*R**(5*(8-i)),432,256).astype(float); r=[]
    for n,o in (('diffusion',np.load(H+'/../source/data/zoom.npz')['o'][i]),('bayer4',ordered(im,pal,B4)),('bayer2',ordered(im,pal,B2))):
        b=zoom.planar(o); a=np.frombuffer(b,np.uint8).reshape(256,5,54); c=a.transpose(1,0,2).tobytes(); r.append((n,o,lz(b,'%d'%i),lz(c,'%d'%i),len(zlib.compress(b,9)),len(zlib.compress(c,9))))
    return r
if __name__=='__main__':
    with Pool(3) as p: q=p.map(job,(0,4,8))
    S=Image.new('RGB',(864,768))
    for n in range(3):
        print(q[0][n][0],'lz lines/planes, zlib lines/planes',[x[n][2:] for x in q])
        if n: [S.paste(Image.fromarray((pal[x[n][1]]*17).astype(np.uint8)),((n-1)*432,k*256)) for k,x in enumerate(q)]
    S.save(H+'/../check/packs.png')
