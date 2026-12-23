"""Writes everything that the demo needs from the trained network into one small file."""
from export import *
d=np.load('dirs.npz'); c_=np.load('cand.npy'); import os; R=os.environ.get('OUT','../')
W1_=W1.astype(np.int8); step=lambda v:np.round(.3*32*v).astype(np.int8)
np.savez_compressed(R+'network.npz',P=P.astype(np.uint8),Q=Q.astype(np.uint8),W1=W1_,W2=W2.astype(np.uint8),b1=b1,b2=b2,G1=G1,G2=G2,bias=bias,faces=c_[[57,33,39,59,42,13,15,31]].astype(np.int8),smile=step(d['smile']),male=step(d['male']))
import os; print(os.path.getsize(R+'network.npz'),'bytes'); assert SH==8 and U==176 and OFF==38
