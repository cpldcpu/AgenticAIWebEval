import math
GX,GZ=64,40
def fsin(a): return int(16383*math.sin((a%1024)/1024*2*math.pi))
def hh(i,j):
    dx=i-42; dz=j-9
    bowl=int((dx*dx*3+dz*dz*7)/12); r1=(fsin(i*48)*fsin(j*70+200))>>21; r2=fsin(i*23+j*41)>>9
    return bowl+r1+r2+96
H=[[hh(i,j) for i in range(GX)] for j in range(GZ)]
def hb(x,z):
    x=max(0,min(x,(GX-1)*256-1)); z=max(0,min(z,(GZ-1)*256-1))
    i,j=x>>8,z>>8; fx,fz=x&255,z&255
    a=H[j][i]*(256-fx)+H[j][i+1]*fx; b=H[j+1][i]*(256-fx)+H[j+1][i+1]*fx
    return (a*(256-fz)+b*fz)>>16
import sys
g=int(sys.argv[1]); m=int(sys.argv[2])
px,pz,vx,vz=6<<8,33<<8,0,0
for n in range(240):
    h=hb(px,pz)
    if n%20==0: print(n,px>>8,pz>>8,h)
    gx=hb(px+64,pz)-hb(px-64,pz); gz=hb(px,pz+64)-hb(px,pz-64)
    vx=int(vx*m/256)-gx*g; vz=int(vz*m/256)-gz*g
    px+=vx>>2; pz+=vz>>2
print('end',px>>8,pz>>8,hb(px,pz), 'min', min(min(r) for r in H))
