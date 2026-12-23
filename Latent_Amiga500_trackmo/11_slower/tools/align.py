"""align.py inner outer guess_of_scale ...: scale and shift that lay an inner picture into the next outer one (SIFT, similarity by RANSAC)"""
import sys, cv2, numpy as np
D='source/art/agy/'
def fit(a,b,s,near=None):
    A,B=cv2.imread(D+a),cv2.imread(D+b); up=2
    a2=cv2.resize(cv2.resize(A,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC); b2=cv2.resize(B,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC)
    S=cv2.SIFT_create(8000,contrastThreshold=.008); ka,da=S.detectAndCompute(cv2.cvtColor(a2,6),None); kb,db=S.detectAndCompute(cv2.cvtColor(b2,6),None)
    m=[x for x,y in cv2.BFMatcher().knnMatch(da,db,k=2) if x.distance<.8*y.distance]
    p=np.float32([ka[x.queryIdx].pt for x in m])/(s*up); q=np.float32([kb[x.trainIdx].pt for x in m])/up
    M,i=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=2); g=i[:,0]>0
    return M,int(g.sum()),len(m),np.linalg.norm(p@M[:,:2].T+M[:,2]-q,axis=1)[g].mean()
if __name__=='__main__':
    for k in range(1,len(sys.argv),3):
        a,b,s=sys.argv[k:k+3]; M,n,t,e=fit(a,b,float(s)); print(a,b,n,'of',t,'err %.2f px'%e,'scale %.4f'%M[0,0],'shift',M[:,2].round(1),'turn',M[0,1].round(4))
