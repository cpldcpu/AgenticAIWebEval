"""Candidates for the story, and the directions smile and female/male in the 32 numbers."""
from export import *; import c64
from PIL import Image, ImageDraw
def enc(rgb):
    x=c64.prep(rgb); s=np.sort(x.reshape(len(x),-1),1); x=np.clip(x/s[:,int(.965*2304)][:,None,None]*.92,0,1).astype(np.float32)
    with torch.no_grad(): return (4*torch.tanh(e(torch.from_numpy(x))[0]/4)).numpy()
Zs=[];L=[]
for f in ('f2','f3'): a=np.load(f'data/{f}.npy',mmap_mode='r'); Zs+=[enc(np.array(a[i:i+1000])) for i in range(0,8000,1000)]; L.append(np.load(f'data/{f}_lab.npy')[:8000])
Zs=np.concatenate(Zs); L=np.concatenate(L); smile=(L%2==1); male=(L>=2)
D=np.stack([((s==1)*2.-1) for s in (smile,male)],1); A=np.concatenate([D,np.ones((len(D),1))],1); W=np.linalg.lstsq(A,Zs,rcond=None)[0][:2]*2; print('length of the directions (in standard deviations)',np.linalg.norm(W,axis=1)); np.savez('dirs.npz',smile=W[0],male=W[1],std=Zs.std(0),mean=Zs.mean(0))
rng=np.random.default_rng(77); cand=[]
for i in range(72): k=rng.integers(0,len(Zs),3); w=rng.random(3)+.25; w/=np.sqrt((w*w).sum()); cand.append(np.clip(np.round((Zs[k]*w[:,None]).sum(0)*32),-127,127).astype(int))
np.save('cand.npy',np.stack(cand)); s=Image.new('RGB',(12*130,6*140))
for i,z in enumerate(cand): im=Image.fromarray(c64.show(np.clip(fwd(z)['out']/U,0,1),'sepia4',False)).resize((128,128),Image.BOX); s.paste(im,(i%12*130,i//12*140+10)); ImageDraw.Draw(s).text((i%12*130+3,i//12*140),str(i),fill=(255,255,255))
s.save('t.png'); s=Image.new('RGB',(9*130,4*130))
for j,i in enumerate((3,20)):
    for d in range(2):
        for k in range(9): s.paste(Image.fromarray(c64.show(np.clip(fwd(np.clip(np.round(cand[i]+(k-4)*.45*32*W[d]),-127,127).astype(int))['out']/U,0,1),'sepia4',False)).resize((128,128),Image.BOX),(k*130,(j*2+d)*130))
s.save('t2.png')
