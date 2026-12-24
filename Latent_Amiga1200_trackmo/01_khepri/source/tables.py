# tables and textures for the rotator -> src/tables.h
import numpy as np,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sim')); from floor import tile
def arr(n,t,a,per=16): a=list(map(int,a)); return f'static const {t} {n}[{len(a)}] = {{'+','.join(map(str,a))+'};\n'
o='// made by tables.py\n#pragma once\n'
o+=arr('sine','s16',np.round(16384*np.sin(np.arange(1280)*2*np.pi/1024)))
o+=arr('log_m','u16',np.round(128*np.log2(np.arange(4096,8193)/4096)))        # 128 steps an octave
o+=arr('exp_m','u16',np.round(32768*2**(np.arange(128)/128)))
def pal(tex,light):
    p=np.zeros((256,3))
    for i in range(256):
        u=sum((i>>(2*k)&1)<<k for k in range(4)); v=sum((i>>(2*k+1)&1)<<k for k in range(4))
        if light:
            c=tex[v&7,u&7]; l=(i>>6)/3; p[i]=c*[.10,.14,.30]*(1-l)+np.clip(c*[1.2,1.05,.85],0,255)*l
        else: p[i]=tex[v,u]
    p=p.clip(0,255).round().astype(int); return [w for r,g,b in p for w in ((r>>4)<<8|(g>>4)<<4|b>>4,(r&15)<<8|(g&15)<<4|b&15)]
o+=arr('pal_floor','u16',pal(tile(16,16),0)); o+=arr('pal_lamp','u16',pal(tile(8,8),1))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'src','tables.h'),'w').write(o)
