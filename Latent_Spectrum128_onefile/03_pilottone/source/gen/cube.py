"""exact model of the live cube: same steps and roundings as the Z80"""
import numpy as np
SIN=[round(127*np.sin(i*np.pi/128)) for i in range(256)]; H=128; D=320; K=43000; LIM=3175
def s8(v): v&=255; return v-256 if v>127 else v
REC=[min(255,round(K/(D+s8(z)))) for z in range(256)]
INV=[0,65535]+[65536//d for d in range(2,129)]
f5=lambda v: tuple((c>>3)+(c>>4)+(c>>7)+(c>>8) for c in v)
neg=lambda v: tuple(-c for c in v); add=lambda *vs: tuple(map(sum,zip(*vs)))
POP=[bin(i).count('1') for i in range(256)]
def axes(a,b):
    sa,ca,sb,cb=SIN[a&255],SIN[a+64&255],SIN[b&255],SIN[b+64&255]
    return (127*ca,sa*sb,-sa*cb),(0,127*cb,127*sb),(127*sa,-ca*sb,ca*cb)
def mr(x,r): q=(abs(x)*r+128)>>8; return q if x>=0 else -q
def proj(p): x,y,z=[s8((v+128)>>8) for v in p]; r=REC[z&255]; return mr(x,r)+64,mr(y,r)+64
def offs(n): return [((2*k+1)*abs(n)>>4)*(1 if n>=0 else -1) for k in range(8)]
MAXN=32
def seg(buf,p,q,rec=None):
    if p[0]>q[0]: p,q=q,p
    dx=q[0]-p[0]
    if not dx: return
    dy=abs(q[1]-p[1]); m=dy*(INV[dx]>>8)+(dy*(INV[dx]&255)>>8); m=m if q[1]>=p[1] else -m
    Y=p[1]*256+128; x=p[0]; left=dx
    while left:
        c=x>>3; ya=Y>>8; n=min(left,8-(x&7)); d=((Y+8*m)>>8)-ya
        if n==8 and abs(d)<=MAXN:
            for k,o in enumerate(offs(d)): buf[(ya+o)&127,x+k]^=1
            Y+=8*m
        else:
            for k in range(n): buf[(Y>>8)&127,x+k]^=1; Y+=m
        if rec is not None: yb=Y>>8; rec[0][c]=min(rec[0][c],ya,yb); rec[1][c]=max(rec[1][c],ya,yb)
        x+=n; left-=n
def picture(a,b,rule=0,stat=None):
    U,V,W=axes(a,b); odd=0
    if U[2]>0: U=neg(U); odd^=1
    if W[2]>0: W=neg(W); odd^=1
    if V[2]>0: V=neg(V); odd^=1
    su,sw,top=U[2]<-LIM,W[2]<-LIM,V[2]<-LIM; assert su or sw
    V1=f5(V); V3=tuple(3*c for c in V1); U1=f5(U); U3=tuple(3*c for c in U1)
    lv=[V,V3,V1,neg(V1),neg(V3),neg(V)]; lu=[U,U3,U1,neg(U1),neg(U3),neg(U)]
    F=[proj(add(U,W,v)) for v in lv]; A=[proj(add(U,neg(W),v)) for v in lv]; B=[proj(add(neg(U),W,v)) for v in lv]
    T0=[proj(add(V,W,u)) for u in lu]; T1=[proj(add(V,neg(W),u)) for u in lu]; G=T1[5]
    def clamp(e):                       # rounding must not put a stripe's corner beside the outline
        a,b=sorted((e[0][0],e[5][0])); return [e[0]]+[(min(max(x,a),b),y) for x,y in e[1:5]]+[e[5]]
    if su: A=clamp(A)
    if sw: B=clamp(B)
    if su!=sw: F=clamp(F)
    if top: T1=clamp(T1)
    C=np.zeros((H,136),int); S=np.zeros((H,136),int); ns=0
    def cs(*e):
        for p,q in e: seg(C,p,q)
    if su: cs(*[(F[k],A[k]) for k in (1,2,3,4)],(A[1],A[2]),(A[3],A[4]))
    if sw: cs(*[(F[k],B[k]) for k in (1,2,3,4)],(B[1],B[2]),(B[3],B[4]))
    if su!=sw: cs((F[1],F[2]),(F[3],F[4]))
    if top: cs(*[(T0[k],T1[k]) for k in (1,2,3,4)],(T0[1],T0[2]),(T0[3],T0[4]),(T1[1],T1[2]),(T1[3],T1[4]))
    # outline, from the lower front corner around
    loop=[F[5]]+([A[5],A[0]] if su else [F[0]]+([A[0]] if top else []))+([G] if top else [F[0]] if su and sw else [])+([B[0],B[5]] if sw else ([B[0]] if top else [])+[F[0]])
    up=[[255]*17,[0]*17]; lo=[[255]*17,[0]*17]
    for p,q in zip(loop,loop[1:]+loop[:1]): seg(S,p,q,up if (p[0]<q[0])^odd^FLIP else lo)
    xs=[p[0] for p in loop]; xL,xR=min(xs),max(xs)
    return C,S,up,lo,xL,xR
FLIP=1
def screen(C,S,up,lo,xL,xR,rule=11):
    bits=np.zeros((H,128),int); att=np.zeros((16,16),int)
    c=np.bitwise_xor.accumulate(C,0); s=np.bitwise_xor.accumulate(S,0)
    pk=lambda r: int(''.join(map(str,r)),2)
    ne=ni=0
    for col in range(xL>>3,((xR-1)>>3)+1):
        full=not((col==xL>>3 and xL&7) or (col==xR>>3 and xR&7))
        r0=max(0,up[0][col]-2)>>3; r1=min(16,(lo[1][col]+7)>>3); i0=(up[1][col]+7)>>3; i1=lo[0][col]>>3
        if not full: r0=max(0,r0-1); r1=min(16,r1+1)      # a narrow strip: a stripe may end a few lines beside the outline
        if not full or i1<=i0: i0=i1=r1
        X=slice(col*8,col*8+8)
        for r in range(r0,r1):
            Yy=slice(r*8,r*8+8)
            if i0<=r<i1: bits[Yy,X]=c[Yy,X]; att[r,col]=0x15; ni+=1
            else:
                ne+=1; bits[Yy,X]=s[Yy,X]
                if rule==0: q=(c[Yy,X]&s[Yy,X]).sum()*2>s[Yy,X].sum()
                else:
                    ln={1:[7 if r<i0 else 0],2:[3,7] if r<i0 else [0,4],3:[4],4:[1,3,5,7],5:[5] if r<i0 else [2],6:[1,5],7:[3,5],8:[2,6],9:[3,7],10:[1,7],11:[3,4]}[rule]
                    q=sum(POP[pk(c[r*8+l,X])] for l in ln)*2>sum(POP[pk(s[r*8+l,X])] for l in ln)
                att[r,col]=5 if q else 2
    return bits,att,(ne,ni)
def look(bits,att):
    a=att.repeat(8,0).repeat(8,1); return np.where(bits>0,a&7,a>>3)

def motion(n, speed=3):
    """angles of picture n"""
    t = 0 if n < 1 else (n * 2) & 255; return (n * speed) & 255, mr(SIN[t], 52)
