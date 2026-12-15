import numpy as np, sys
exec(open('model.py').read().split("target=img*2-1")[0])
target=img*2-1
R=int(sys.argv[1]); lr=float(sys.argv[2]); E=int(sys.argv[3])
rng=np.random.default_rng(3)
U=rng.normal(0,0.3,(W,R)); V=rng.normal(0,0.3,(H,R))
idx=[(y,x) for y in range(H) for x in range(W)]
def show(ep):
    out=np.tanh(U@V.T).T
    print('epoch',ep,'mse %.3f'%np.mean((out-target)**2))
    for r in range(H): print(''.join(' .:-=+*#%@'[int(np.clip((v+1)/2,0,0.999)*10)] for v in out[r]))
for ep in range(1,E+1):
    for k in rng.permutation(len(idx)):
        y,x=idx[k]; s=U[x]@V[y]; o=np.tanh(s); g=(o-target[y,x])*(1-o*o)
        gu=g*V[y]; gv=g*U[x]; U[x]-=lr*gu; V[y]-=lr*gv
    if ep in (1,2,4,8,E): print('epoch',ep,'mse %.3f'%np.mean((np.tanh(U@V.T).T-target)**2))
show(E)
