"""Faces from the pico-faces float model: teach.py out.npy seed count [w]  -> 64x64 RGB uint8 + class + noise seed"""
import sys, time, numpy as np, torch
import os; R=os.environ['PICO_FACES']                       # a clone of github.com/cpldcpu/pico-faces; sys.path.insert(0,R)
from train.dit.model import build_model
from train.vae.model import build_vae
C=R+'/checkpoints/m3_decD_deep_full/'; torch.set_num_threads(2); torch.manual_seed(int(sys.argv[2])); N=int(sys.argv[3]); B=128
d=torch.load(C+'dit_fp.pt',map_location='cpu',weights_only=True); net=build_model(d['cfg']); cl=lambda D:{k.replace('_orig_mod.',''):v for k,v in D.items()}; net.load_state_dict({**cl(d['model']),**cl(d['ema'])}); net.eval()
from numpy._core import multiarray as ma
with torch.serialization.safe_globals([(ma.scalar,'numpy.core.multiarray.scalar'),(np.dtype,'numpy.dtype'),type(np.dtype('float64')),type(np.dtype('float32'))]):
    v=torch.load(C+'vae_final.pt',map_location='cpu',weights_only=True)
vae=build_vae(v['cfg']) ; vae.load_state_dict({**cl(v['model']),**cl(v.get('ema') or {})}); vae.eval()
s=np.load(C+'latent_stats.npz'); K=list(s); mean,std=(torch.tensor(s[k]).float().view(1,-1,1,1) for k in ('mean','std')) if 'mean' in K else (torch.tensor(s[K[0]]).float().view(1,-1,1,1),torch.tensor(s[K[1]]).float().view(1,-1,1,1)); print(K)
out=np.lib.format.open_memmap(sys.argv[1],'w+',np.uint8,(N,64,64,3)); lab=np.zeros(N,np.uint8); t0=time.time()
vae=vae.to(memory_format=torch.channels_last)
with torch.inference_mode(), torch.autocast('cpu',torch.bfloat16):
    for i in range(0,N,B):
        n=min(B,N-i); z=torch.randn(n,8,16,16); y=torch.randint(0,4,(n,)); w=torch.where(torch.rand(n)<.6,3.,1.5).view(-1,1,1,1); lab[i:i+n]=y
        for k in range(8):
            t=1-k/8; vv=net(torch.cat([z,z]),torch.full((2*n,),t),torch.cat([y,torch.full((n,),4)])); vv=vv.float(); a,b=vv[:n],vv[n:]; z=z-(b+w*(a-b))/8
        im=vae.decoder((z*std+mean).to(memory_format=torch.channels_last)).float().clamp(-1,1); im=torch.nn.functional.avg_pool2d((im+1)*127.5,2)
        out[i:i+n]=im.permute(0,2,3,1).round().byte().numpy()
        if i%(B*20)==0: print(i+n,round((i+n)/(time.time()-t0),2),'faces/s',flush=True)
np.save(sys.argv[1].replace('.npy','_lab.npy'),lab)
