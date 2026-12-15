import numpy as np, wave, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w=wave.open('gradient.wav'); sr=w.getframerate()
a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).reshape(-1,2).astype(np.float32)/32768
m=a.mean(1); t0=np.argmax(np.abs(a).max(1)>0.006)/sr
bar=16*4.5/49.92
fig,ax=plt.subplots(2,1,figsize=(18,8))
ax[0].specgram(m[int(t0*sr):],NFFT=2048,Fs=sr,noverlap=1024,cmap='magma',vmin=-110); ax[0].set_ylim(0,5000)
for b in [8,24,40,56,68,84,88]: ax[0].axvline(b*bar,color='c',lw=0.8)
rl=[];rr=[]
for b in range(90):
    s=int((t0+b*bar)*sr); e=int((t0+(b+1)*bar)*sr)
    rl.append(20*np.log10(np.sqrt(np.mean(a[s:e,0]**2))+1e-9)); rr.append(20*np.log10(np.sqrt(np.mean(a[s:e,1]**2))+1e-9))
ax[1].plot(rl,label='L ch0+3 drums/lead'); ax[1].plot(rr,label='R ch1+2 bass/chords'); ax[1].legend(); ax[1].grid()
plt.tight_layout(); plt.savefig('analysis.png',dpi=65); print('t0 %.2f'%t0)
