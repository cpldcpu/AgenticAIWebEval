import sys, numpy as np, c64
o=[]
for f in sys.argv[2:]:
    a=np.load(f,mmap_mode='r')
    for i in range(0,len(a),2000):
        b=np.array(a[i:i+2000]); b=b[b.reshape(len(b),-1).max(1)>0]
        if len(b): o.append(c64.prep(b))
x=np.concatenate(o); s=np.sort(x.reshape(len(x),-1),1); hi=s[:,int(.965*2304)]; x=np.clip(x/hi[:,None,None]*.92,0,1)   # every face is lit equally well
print(x.shape,x.mean()); np.save(sys.argv[1],x.astype(np.float32))
