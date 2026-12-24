"""KELVIN's bar: a square cross-section with a flute in every side, seen edge-on from 192 angles over 90 degrees.
Each of these slices is one line of the bitmap; the program picks one for every line of the screen."""
from ted import *
def slices(half=42.,cham=.80,flute=8.5,x0=W/2,seed=0):
    out=np.zeros((192,W)); mask=np.zeros((192,W),bool)
    xs=np.arange(W)+.5-x0
    # outline of the cross-section as a fine polygon, with a flute in the middle of every side
    pts=[]; hot=[]
    s=half; c=s*cham
    prof=[]
    for u in np.linspace(-c,c,400):
        g=max(0,1-(u/flute)**2)**.5 if abs(u)<flute else 0
        prof.append((s-g*flute*.9,u,g))
    P=[]
    for q in range(4):
        a=q*np.pi/2; ca,sa=np.cos(a),np.sin(a)
        for x,y,g in prof: P.append((x*ca-y*sa,x*sa+y*ca,g))
    P=np.array(P); Q=np.roll(P,-1,0)
    for k in range(192):
        a=k*np.pi/2/192; ca,sa=np.cos(a),np.sin(a)
        A=np.c_[P[:,0]*ca-P[:,1]*sa,P[:,0]*sa+P[:,1]*ca]; B=np.c_[Q[:,0]*ca-Q[:,1]*sa,Q[:,0]*sa+Q[:,1]*ca]
        z=np.full(W,-1e9); b=np.zeros(W)
        t=B-A; ln=np.hypot(*t.T)+1e-9; n=np.c_[t[:,1],-t[:,0]]/ln[:,None]      # outward
        for i in range(len(A)):
            if n[i,1]<=0: continue
            lo,hi=sorted((A[i,0],B[i,0])); j=np.where((xs>=lo)&(xs<=hi))[0]
            if len(j)==0: continue
            zz=(A[i,1]+B[i,1])/2; m=zz>z[j]; j=j[m]; z[j]=zz
            lam=max(0,n[i]@np.array([-.62,.78]))
            g=(P[i,2]+Q[i,2])/2
            b[j]=.10+.80*lam**1.3
            if g>0: b[j]=np.where(g>.35,1.,.0)
        out[k]=b; mask[k]=z>-1e8
    return out,mask
if __name__ == '__main__':
    import os
    from plates import OUT
    o, m = slices(half=46.)
    d = .28 + .72 * o
    d[:, 120:200] = np.where(o[:, 120:200] < .02, 0, np.clip((d[:, 120:200] - .28) / .72, 0, 1))      # the ten columns in the middle have a second, darker shade
    d[:, 200:] = np.clip(d[:, 200:] / .6, 0, 1)                             # the dark side: a darker colour, more of it
    d = np.where(o < .02, 0, d)
    bits = (d > bn(192, W) * .92 + .04) & m
    np.packbits(bits, axis=1).reshape(24, 8, 40).swapaxes(1, 2).tofile(os.path.join(OUT, 'rod_bm.bin'))      # slice k: row k >> 3, line k & 7
    # colours by temperature: bright shade, dark shade of the ten columns in the middle; the last level is black
    fg = [0x4d, 0x3d, 0x2d, 0x12, 0x22, 0x32, 0x38, 0x48, 0x58, 0x69, 0x79, 0x77, 0x71]
    bg = [0x0d, 0x0d, 0x0d, 0x02, 0x02, 0x02, 0x12, 0x08, 0x18, 0x28, 0x29, 0x39, 0x49]
    dk = [0x2d, 0x1d, 0x1d, 0x02, 0x12, 0x22, 0x28, 0x28, 0x38, 0x48, 0x49, 0x59, 0x69]
    lum, hue = (lambda b, f: (b & 0x70) | f >> 4), (lambda b, f: (f & 15) << 4 | b & 15)
    t = dict(rlo_i=[lum(b, f) for b, f in zip(bg, fg)], rhu_i=[hue(b, f) for b, f in zip(bg, fg)],
             rlo_e=[lum(0, f) for f in fg], rhu_e=[hue(0, f) for f in fg],
             rlo_r=[lum(0, f) for f in dk], rhu_r=[hue(0, f) for f in dk])
    t = {k: v + [0] for k, v in t.items()}
    t['sintab'] = [round(127 * math.sin(i * math.pi / 128)) & 255 for i in range(256)]
    with open(os.path.join(OUT, 'rod.inc'), 'w') as f:
        f.write(f'RLEV = {len(fg)}\n' + ''.join(f'{k}: .byte ' + ','.join(map(str, v)) + '\n' for k, v in t.items()))
    x = np.nonzero(m.any(0))[0]
    print('rod: columns', x[0] // 8, 'to', x[-1] // 8)
