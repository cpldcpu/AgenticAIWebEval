# Prototype of the on-Amiga model: random sine features (frozen first layer) + trained linear readout.
# Target: 40x32 chunky image of the LATENT logo. Integer-ish to mimic the 68000 version.
import numpy as np, sys
W,H=40,32
font={ # 5x7
'L':["1....","1....","1....","1....","1....","1....","11111"],
'A':[".111.","1...1","1...1","11111","1...1","1...1","1...1"],
'T':["11111","..1..","..1..","..1..","..1..","..1..","..1.."],
'E':["11111","1....","1....","1111.","1....","1....","11111"],
'N':["1...1","11..1","1.1.1","1..11","1...1","1...1","1...1"],
}
img=np.zeros((H,W))
x0=2; y0=9
for ch in "LATENT":
    g=font[ch]
    for r in range(7):
        for c in range(5):
            if g[r][c]=='1': img[y0+2*r:y0+2*r+2, x0+c]=1
    x0+=6
target=img*2-1  # -1..1
K=int(sys.argv[1]) if len(sys.argv)>1 else 64
rng=np.random.default_rng(1)
ys,xs=np.mgrid[0:H,0:W]; X=(xs/W*2-1).ravel(); Y=(ys/H*2-1).ravel()
fx=rng.normal(0,float(sys.argv[2]) if len(sys.argv)>2 else 12,K); fy=rng.normal(0,6,K); ph=rng.uniform(0,2*np.pi,K)
phi=np.sin(np.outer(X,fx)+np.outer(Y,fy)+ph)   # P x K
phi=np.round(phi*127)/127
w=np.zeros(K); lr=float(sys.argv[3]) if len(sys.argv)>3 else 0.02
t=target.ravel(); order=rng.permutation(len(t))
for ep in range(40):
    for i in order:
        e=t[i]-phi[i]@w; w+=lr*e*phi[i]
    if ep in (0,1,3,7,15,39):
        out=(phi@w).reshape(H,W); print('epoch',ep+1,'mse %.3f'%np.mean((out-target)**2))
        for r in range(H): print(''.join(' .:-=+*#%@'[int(np.clip((v+1)/2,0,0.999)*10)] for v in out[r]))
