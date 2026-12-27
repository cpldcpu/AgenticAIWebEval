(()=>{
let M=Math,D=document,C=D.createElement('canvas'),g=C.getContext('webgl2'),P=D.createElement('div'),H=+location.hash.slice(1)||1440,
W=H*16/9|0,sh=4096,T=3553,F=36160,f=g.createFramebuffer(),p=g.createProgram(),v=[],PI=M.PI,TAU=2*PI,cos=M.cos,sin=M.sin,i
if(window.CAP)W=CAPW,H=CAPH //DEV
D.body.style='margin:0;background:#000;display:grid;place-items:center;height:100vh;color:#eee'
D.body.append(C,P)
C.style='width:min(100vw,178vh)'
P.style='position:absolute;font:1.45vw Georgia;letter-spacing:.6em;text-align:center;text-shadow:0 2px 16px #000'
C.width=W;C.height=H
for(i=0;i<2;i++){
 let s=g.createShader(35633-i)
 g.shaderSource(s,'#version 300 es\n'+(i?'uniform highp sampler2DShadow B;\n':'#define VERTEX\n')+SCENE_SRC)
 g.compileShader(s);g.attachShader(p,s)
 if(!g.getShaderParameter(s,35713))console.error(g.getShaderInfoLog(s)) //DEV
}
g.linkProgram(p);g.flush()

// Geometry helpers: 8 floats/vtx: px,py,pz,part, nx,ny,nz, mat+ao
let pv=(a,pt,n,m)=>v.push(...a,pt,...n,m),
ft=(a,b,c,pt,m)=>{
 let x=b[0]-a[0],y=b[1]-a[1],z=b[2]-a[2],X=c[0]-a[0],Y=c[1]-a[1],Z=c[2]-a[2]
 let nx=y*Z-z*Y,ny=z*X-x*Z,nz=x*Y-y*X,l=M.hypot(nx,ny,nz)||1,n=[nx/l,ny/l,nz/l]
 pv(a,pt,n,m);pv(b,pt,n,m);pv(c,pt,n,m)
},
fq=(a,b,c,d,pt,m)=>{ft(a,b,c,pt,m);ft(a,c,d,pt,m)},
lathe=(cx,cz,pr,n,pt)=>{
 for(let s=0;s<pr.length-4;s+=4){
  let [r0,y0,m0,a0,r1,y1,,a1]=pr.slice(s,s+8),dr=r1-r0,dy=y1-y0,dl=M.hypot(dr,dy)||1,nr=dy/dl,ny=-dr/dl,ma=m0+a0,mb=m0+a1
  for(let j=0;j<n;j++){
   let t0=j*TAU/n,t1=(j+1)*TAU/n,c0=cos(t0),s0=sin(t0),c1=cos(t1),s1=sin(t1)
   let p0=[cx+r0*c0,y0,cz+r0*s0],p1=[cx+r0*c1,y0,cz+r0*s1],q0=[cx+r1*c0,y1,cz+r1*s0],q1=[cx+r1*c1,y1,cz+r1*s1],n0=[nr*c0,ny,nr*s0],n1=[nr*c1,ny,nr*s1]
   pv(p0,pt,n0,ma);pv(q0,pt,n0,mb);pv(q1,pt,n1,mb);pv(p0,pt,n0,ma);pv(q1,pt,n1,mb);pv(p1,pt,n1,ma)
  }
 }
},
poly=(flat,ax,az,y0,y1,bev,pt,mT,smth=0)=>{
 let pts=[],b=mT==6||mT==5,mB=b?mT:1,mS=b?mT:8
 for(let i=0;i<flat.length;i+=2)pts.push([flat[i],flat[i+1]])
 for(let s=0;s<smth;s++){
  let np=[],m=pts.length
  for(let i=0;i<m;i++){let a=pts[i],b=pts[(i+1)%m];np.push([a[0]*.78+b[0]*.22,a[1]*.78+b[1]*.22],[a[0]*.22+b[0]*.78,a[1]*.22+b[1]*.78])}
  pts=np
 }
 let area=0,n=pts.length
 for(let i=0;i<n;i++)area+=(pts[(i+1)%n][0]-pts[i][0])*(pts[(i+1)%n][1]+pts[i][1])
 if(area>0)pts.reverse()
 let inn=pts.map(([x,z],i)=>{
  let p=pts[(i-1+n)%n],q=pts[(i+1)%n],dx=q[0]-p[0],dz=q[1]-p[1],l=M.hypot(dx,dz)||1,nx=-dz/l,nz=dx/l
  if(nx*(ax-x)+nz*(az-z)<0)nx=-nx,nz=-nz
  return [x+nx*bev,z+nz*bev,-nx,-nz]
 }),qv=(a,b,c,d,n0,n1,m)=>{pv(a,pt,n0,m);pv(b,pt,n1,m);pv(c,pt,n1,m);pv(a,pt,n0,m);pv(c,pt,n1,m);pv(d,pt,n0,m)}
 for(let i=0;i<n;i++){
  let j=(i+1)%n,p0=pts[i],p1=pts[j],q0=inn[i],q1=inn[j]
  let A=[q0[0],y1,q0[1]],B=[q1[0],y1,q1[1]],C=[p1[0],y1-bev,p1[1]],D=[p0[0],y1-bev,p0[1]],E=[p1[0],y0,p1[1]],F=[p0[0],y0,p0[1]]
  pv([ax,y1,az],pt,[0,1,0],mT+.95);pv(B,pt,[0,1,0],mT+.95);pv(A,pt,[0,1,0],mT+.95)
  if(smth){
   qv(A,B,C,D,[q0[2]*.7,.7,q0[3]*.7],[q1[2]*.7,.7,q1[3]*.7],mB+.95)
   qv(D,C,E,F,[q0[2],0,q0[3]],[q1[2],0,q1[3]],mS+(mT==5?.18:.6))
  }else{fq(A,B,C,D,pt,mB+.95);fq(D,C,E,F,pt,mS+(mT==5?.18:.6))}
  pv([ax,y0,az],pt,[0,-1,0],mS+.3);pv(F,pt,[0,-1,0],mS+.3);pv(E,pt,[0,-1,0],mS+.3)
 }
},
arm=(a,r0,r1,w0,w1,y0,y1,pt,m)=>{
 let ca=cos(a),sa=sin(a),P=(r,w,y)=>[r*ca-w*sa,y,r*sa+w*ca]
 let A=P(r0,w0,y1),B=P(r0,-w0,y1),C=P(r1,-w1,y1),D=P(r1,w1,y1),E=P(r0,w0,y0),F=P(r0,-w0,y0),G=P(r1,-w1,y0),H=P(r1,w1,y0)
 fq(A,B,C,D,pt,m+.95);fq(H,G,F,E,pt,m+.35);fq(A,D,H,E,pt,m+.65);fq(C,B,F,G,pt,m+.65);fq(D,C,G,H,pt,m+.9)
},
screw=(cx,cz,yT,r,ang,pt,mH=5)=>{
 lathe(cx,cz,[r*1.24,yT+.01,1,.95, r*1.02,yT-.06,1,.14, r,yT-.04,mH,.3, r,yT+.09,mH,.95, r*.86,yT+.17,mH,.95, r*.86,yT+.02,mH,.06, 0,yT+.02,mH,.06],48,pt)
 for(let s of [0,PI]){
  let p=[],rr=r*.86;for(let i=0;i<=20;i++){let a=ang+s+.16+(PI-.32)*i/20;p.push(cx+rr*cos(a),cz+rr*sin(a))}
  poly(p,cx-rr*.45*sin(ang+s),cz+rr*.45*cos(ang+s),yT+.02,yT+.17,.015,pt,mH)
 }
},
jewel=(cx,cz,yT,r,pt,ch=1)=>{
 lathe(cx,cz,[...(ch?[r*1.58,yT+.01,1,.18, r*1.48,yT+.12,7,.95, r*1.12,yT+.13,7,.95, r*.98,yT+.04,7,.18]:[r*1.42,yT+.01,1,.95, r*.98,yT+.02,1,.18]),
  ...(ch==2?[r*.97,yT+.04,6,.25, r*.84,yT+.14,6,.95, r*.5,yT+.2,6,.95, 0,yT+.22,6,.95]
   :[r*.97,yT+.04,6,.25, r*.9,yT+.13,6,.95, r*.68,yT+.14,6,.95, r*.44,yT+.06,6,.85, r*.2,yT+.03,6,.4, r*.19,yT+.03,1,.5, r*.17,yT+.11,1,.95, 0,yT+.13,1,.95])],64,pt)
},
gear=(y0,y1,rP,nT,nSp,rH,pt,mat)=>{
 let club=nSp==3,mod=2*rP/nT,rR=rP-(club?1.98:1.15)*mod,rT=rP+(club?1.14:.88)*mod,rIn=nSp?rR-(club?.24:M.max(.36,rP*.13)):0
 lathe(0,0,[rR,y1,mat,.95, rIn,y1,mat,.95, rIn,y0,mat,.55, rR,y0,mat,.35],72,pt)
 let pr=club?[0,rR,.13,rR, .5,2.95,.57,2.93, .46,3.1,.68,rT]:[0,rR,.52,rR, .1,rP,.42,rP, .18,rT,.34,rT]
 for(let i=0;i<nT;i++){
  let a0=i*TAU/nT,da=TAU/nT
  for(let k=0;k<pr.length-4;k+=4){
   let P=(j,y)=>[pr[k+j+1]*cos(a0+da*pr[k+j]),y,pr[k+j+1]*sin(a0+da*pr[k+j])]
   let b0=P(0,y1),f0=P(2,y1),b1=P(4,y1),f1=P(6,y1),B0=P(0,y0),F0=P(2,y0),B1=P(4,y0),F1=P(6,y0)
   fq(b0,f0,f1,b1,pt,mat+.95);fq(B0,B1,F1,F0,pt,mat+.35);fq(b0,b1,B1,B0,pt,mat+.78);fq(f1,f0,F0,F1,pt,mat+.82)
   if(k==pr.length-8)fq(b1,f1,F1,B1,pt,mat+.85)
  }
 }
 if(nSp){
  lathe(0,0,[rH,y0,mat,.45, rH,y1,mat,.95, 0,y1,mat,.95],48,pt)
  for(let s=0;s<nSp;s++)arm(s*TAU/nSp,rH*.9,rIn+.06,club?.13:rH*.22,club?.09:rH*.15,y0+.03,y1-.02,pt,mat)
 }
},
ribbon=(pts,y0,y1,hw,pt,mat)=>{
 for(let i=0;i<pts.length-1;i++){
  let [x0,z0,u0=1]=pts[i],[x1,z1]=pts[i+1],dx=x1-x0,dz=z1-z0,l=M.hypot(dx,dz)||1,nx=-dz/l*hw,nz=dx/l*hw,m0=mat+u0*.95
  let Q=(x,z,y,s)=>[x+s*nx,y,z+s*nz],A=Q(x0,z0,y1,-1),B=Q(x1,z1,y1,-1),C=Q(x1,z1,y1,1),D=Q(x0,z0,y1,1),E=Q(x0,z0,y0,-1),F=Q(x1,z1,y0,-1),G=Q(x1,z1,y0,1),H=Q(x0,z0,y0,1)
  fq(A,B,C,D,pt,m0);fq(D,C,G,H,pt,m0);fq(F,E,H,G,pt,m0);fq(E,F,B,A,pt,m0)
 }
},
arc=(r,a0,a1,s)=>{let o=[];for(let i=0;i<=s;i++){let t=a0+(a1-a0)*i/s;o.push(r*cos(t),r*sin(t))}return o}

// === BUILD THE CALIBRE ===
fq([-200,-2.6,-200],[-200,-2.6,200],[200,-2.6,200],[200,-2.6,-200],0,9.95)
lathe(0,0,[18.8,-2.6,8,.25, 19.4,1.2,8,.9, 19.2,3.9,1,.95, 18.4,4.7,8,.95, 16.6,4.7,1,.95, 16.1,4.2,8,.65, 16,0,8,.3],128,0)
lathe(0,0,[16,-2.2,8,.35, 16,3.4,8,.65, 15.7,3.4,1,.95, 15.7,0,8,.35, 15.7,0,2,.95, 0,0,2,.95],96,0)

// Chaikin-smoothed Horological Bridges (smooth bevel & outline normals)
poly([...arc(15.5,-1.25,.55,24),12.8,7.4,7.4,6.4,5.4,2.8,2.6,-.8,1.2,-5.6,2.2,-11.5],8.8,-1.8,2.6,3.6,.24,0,0,3)
poly([...arc(15.5,.88,2.12,24),-6.4,11.6,-3.8,8.4,-1.4,5.4,-1.6,1.6,-1.4,-1.4,1.4,-1.3,2.2,1.8,4.6,4.2,5.6,7.4,8.6,11.2],.8,6.8,2.9,3.7,.22,0,0,3)
poly([...arc(15.5,2.38,2.62,14),-11.8,7.4,-7.1,5.9,-5.6,5.8,-5.6,5,-7.1,4.9,-10.6,9.2],-9.2,6.5,2.6,3.2,.15,0,0,3)
poly([-10.2,1.9,-10.2,.7,-7.6,.8,-5.8,1,-5.8,1.8,-7.6,2],-8,1.4,2.6,2.95,.1,0,0,3)
poly([...arc(15.5,3.2,3.86,18),-10.4,-9,-8,-6.2,-5.3,-5.7,-4.9,-4.6,-5.3,-3.5,-8,-3.1,-11,-2],-9.4,-4.6,4.3,4.9,.22,0,0,3)
poly([-6.3,-4.4,-6.3,-4.8,-2.7,-4.75,-2.7,-4.45],-4.5,-4.6,4.2,4.38,.05,0,1)
lathe(-2.86,-4.6,[.14,3.88,1,.6, .14,4.25,1,.95],16,0)
let csP=[];for(i=0;i<=16;i++){let a=.38-i*1.56/16;csP.push([11.7+1.85*cos(a),-2.1+1.85*sin(a)])}
ribbon(csP,3.62,3.96,.065,0,1)

let scD=[13.4,-1.4,3.6,.8, 11,-9.6,3.6,.8, 12.2,6.6,3.6,.8, 5.2,9.8,3.7,.8, -4.4,11.8,3.7,.8, .4,12.8,3.7,.8, -12.2,7.1,3.2,.7, -9.4,1.3,2.95,.46, -12.4,-5.2,4.9,.8, -11,-7.5,4.9,.6]
for(i=0;i<scD.length;i+=4)screw(scD[i],scD[i+1],scD[i+2],scD[i+3],i*.7+.6,0)
let jwD=[0,0,3.7,.66,1, 3.4,4.9,3.7,.58,1, -1.6,7.6,3.7,.56,1, -6.3,5.4,3.2,.48,1, -6.3,1.4,2.95,.36,0, -6.3,-4.6,4.9,.72,2]
for(i=0;i<jwD.length;i+=5)jewel(jwD[i],jwD[i+1],jwD[i+2],jwD[i+3],0,jwD[i+4])
for(let s of [-1,1]){let ly=[];for(i=0;i<=36;i++){let t=i/36,a=s*(.32+t*2.2),rr=.78+.22*sin(t*PI);ly.push([-6.3+rr*cos(a),-4.6+rr*sin(a)])}ribbon(ly,5.04,5.1,.04,0,7)}

// MOVING PARTS (non-overlapping Y planes verified by clearance audit)
lathe(0,0,[.48,-4.2,8,.7, .48,.1,8,.7, 2.3,.1,8,.5, 2.3,1.9,1,.95, 1.9,2.15,1,.95, 0,2.2,1,.95],48,1)
let gD=[.1,1.9,2.44,36,0,0,1,8, 3.65,4.15,3.33,32,0,1.2,2,3, 3.65,4.18,5,48,0,1.5,3,3, .55,1.48,5.4,54,0,2,5,4, .55,1.88,1.83,16,0,.6,6,8, 1.88,2.18,4.6,46,5,1.35,6,4, 1.58,2.35,1.36,12,0,.5,7,8, 2.35,2.68,4.2,42,5,1.2,7,4, 1.5,2.7,1.48,12,0,.5,8,8, 1.18,1.5,3.8,48,5,1.1,8,4, 1.18,2.12,1.39,10,0,.42,9,8, 2.12,2.44,2.76,15,3,.7,9,4]
for(i=0;i<gD.length;i+=8)gear(...gD.slice(i,i+8))
screw(0,0,4.15,1.12,.5,2,1);screw(0,0,4.18,1.38,1.1,3,1)
poly([-.5,-.5,.8,-.6,.9,.5,-.5,1.7,-1.7,2.1,-1.8,1.5,-.7,.7],-.2,.4,3.65,4.1,.09,4,1,2);screw(0,0,4.1,.52,.2,4)

// Swiss Lever Pallet Fork in lower plane (y=1.56..1.80) with arms cradling both ruby pallet stones (y=1.60..2.48)
poly([-.35,.2,.35,.2,2.36,1.42,2.6,2.04,2.12,2.3,1.66,1.68,0,.78,-1.66,1.68,-2.12,2.3,-2.6,2.04,-2.36,1.42],0,.9,1.56,1.8,.04,10,1,2)
poly([-.24,.2,.24,.2,.18,-4.15,.62,-4.7,.36,-4.9,.15,-4.5,-.15,-4.5,-.36,-4.9,-.62,-4.7,-.18,-4.15],0,-2,1.56,1.8,.04,10,1,2)
for(let s of [-1,1])poly([s*1.85,1.62,s*2.1,1.46,s*2.44,2.02,s*2.18,2.18],s*2.14,1.82,1.6,2.48,.03,10,6)

// Sleek Glucydur Balance Wheel + gossamer 8-turn specular blued hairspring anchored to stud pin
lathe(0,0,[5.48,3.16,4,.65, 5.48,3.7,1,.95, 5.32,3.78,4,.95, 4.86,3.78,1,.95, 4.76,3.7,4,.75, 4.76,3.16,4,.55, 5.48,3.16,4,.45],128,11)
for(i=0;i<3;i++)arm(i*TAU/3+.4,.78,4.82,.26,.17,3.28,3.6,11,4)
lathe(0,0,[1.46,2.14,1,.7, 1.46,2.4,1,.95, .78,2.4,8,.65, .78,4.15,8,.95, .52,4.28,1,.95, 0,4.28,1,.95],48,11)
lathe(0,1.26,[.15,1.56,6,.85, .15,2.42,6,.95, 0,2.44,6,.95],24,11)
let hs=[];for(i=0;i<=560;i++){let u=i/560,a=u*8*TAU,r=.86+u*2.58;hs.push([r*cos(a),r*sin(a),u])}
ribbon(hs,3.95,4,.012,12,5)

let nVerts=v.length/8,tx=(u,t)=>{g.activeTexture(33984+u);g.bindTexture(T,t)},mkT=(u,lv,fmt,W,H,mn,cmp)=>{
 let t=g.createTexture(),tp=(a,b)=>g.texParameteri(T,a,b);tx(u,t);g.texStorage2D(T,lv,fmt,W,H)
 tp(10242,33071);tp(10243,33071);tp(10241,mn);tp(10240,9729);if(cmp)tp(34892,34894);return t
}
g.bindBuffer(34962,g.createBuffer());g.bufferData(34962,new Float32Array(v),35044)
for(i=0;i<2;i++)g.enableVertexAttribArray(i),g.vertexAttribPointer(i,4,5126,0,32,i*16)

let shadow=mkT(0,1,33190,sh,sh,9729,1),screen=g.createFramebuffer(),w=2*W,l=2*H,
fb=(b,a,t)=>{g.bindFramebuffer(F,b);g.framebufferTexture2D(F,a,T,t,0)}
fb(f,36096,shadow)
g.getExtension('EXT_color_buffer_float')
let image=mkT(1,8,34842,w,l,9987,0),dTex=mkT(2,1,33190,w,l,9729,0)
fb(screen,36064,image);fb(screen,36096,dTex)

g.useProgram(p)
if(!g.getProgramParameter(p,35714))console.error(g.getProgramInfoLog(p)) //DEV
g.uniform1i(g.getUniformLocation(p,'A'),1)
let Rloc=g.getUniformLocation(p,'R'),DUR=104,NPH=DUR*300

// === KINEMATICS ===
let cl=x=>M.max(0,M.min(1,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)}
let phTab=new Float32Array(NPH+1)
for(i=1;i<=NPH;i++){let t=(i-.5)/300;phTab[i]=phTab[i-1]+(t<14?0:t<28?.25:t<36?.25+3.75*sm(28,36,t):t<78?4:t<92?4+4*sin(PI*(t-78)/14):4*(1-sm(92,102.5,t)))/300}

// 7-shot camera choreography (12-stride + sentinel 104)
let S=[
 0,  28,9.5,12.5,  25,11,4.5,     11,3.5,-.5,    9.5,-2,
 14, -9.2,9.8,-.8, -7.2,8.8,-.2,  -6.3,2.3,3.2,  -6.3,2.9,
 28, -9,13,-13.5,  13,12.5,6.5,   -5.5,3.8,-4.2, 4.5,1.2,
 44, 5.5,11.5,14,  -6.5,10,13.5,  .5,2.4,4.2,    -2.5,5.5,
 60, -2,6.4,-14.5, -10.5,6.8,-11.5,-6.3,3.2,-4.6,-6.3,-4.6,
 76, 18,38,26,     -12,42,22,     .5,2,0,        0,0,
 92, -11,9.8,-10,  -13.5,11.5,-11,-6.3,3.8,-4.6, -6.3,-4.6, 104
],ubuf=new Float32Array(32)

let pass=(fb,rw,rh,m,n,cl)=>{g.bindFramebuffer(F,fb);g.viewport(0,0,rw,rh);if(cl)g.clear(cl);ubuf[3]=m;g.uniform4fv(Rloc,ubuf);g.drawArrays(4,0,n)}
let fr=t=>{
 let o=0;for(let k=0;k<84;k+=12)if(t>=S[k])o=k
 let u=cl((t-S[o])/(S[o+12]-S[o])),lm=(a,b)=>a+(b-a)*u
 let ex=lm(S[o+1],S[o+4]),ey=lm(S[o+2],S[o+5]),ez=lm(S[o+3],S[o+6])
 let lx=lm(S[o+7],S[o+10]),ly=S[o+8],lz=lm(S[o+9],S[o+11])
 let foc=M.hypot(ex-lx,ey-ly,ez-lz)+(t>=44&&t<60?4*sm(47,57,t)-2:0)
 let x=cl(t/DUR)*(NPH-1),k=x|0,beats=phTab[k]+(phTab[k+1]-phTab[k])*(x-k)
 let amp=(1.45*sm(14,18,t)+.9*sm(28,36,t))*(1-sm(92,102.5,t))
 let balA=amp*sin(beats*PI),bI=beats|0,bF=beats-bI
 let palA=(bI&1?1-2*sm(.42,.58,bF):2*sm(.42,.58,bF)-1)*.17*(t>=14)
 let escA=(bI+sm(.44,.64,bF))*(TAU/30)+.15
 let g4A=-escA*(10/48),g3A=-g4A*(12/42),g6A=-g3A*(12/46),g5A=-g6A*(16/54)
 let wRaw=t<1.5?0:t>13?12:(t-1.5)*(12/11.5),wI=wRaw|0,wF=wRaw-wI
 let crnA=(wI+sm(.05,.72,wF))*.42,ratA=-crnA*(32/48)
 let clkA=sin(cl((wF-.05)/.67)*PI)*.14*(t>1.5&&t<13)
 let lamp=sm(58,66,t)*(1-sm(94,103,t))
 ubuf.set([0,0,0,0, ex,ey,ez,.56, lx,ly,lz,foc, t>=76&&t<92?.14:.46,lamp,balA,palA, escA,g4A,g3A,g6A, g5A,ratA,crnA,clkA, crnA*3.2,W,H])
 g.enable(2929);tx(0,null);tx(1,null);pass(f,sh,sh,1,nVerts,256)
 g.clearColor(0,0,0,200);tx(0,shadow);pass(screen,w,l,0,nVerts,16640)
 g.disable(2929);tx(1,image);g.generateMipmap(T);pass(null,W,H,2,3,0)
 let tx0=t<10?'ESCAPEMENT':'<small>LATENT 82 - GEMINI 4 NEON</small>',st=P.style
 if(P.innerHTML!=tx0)P.innerHTML=tx0
 st.top=t<10?'13%':'78%'
 st.opacity=M.max(cl(M.min((t-1.5)/1.5,(9-t)/1.5)),cl(M.min((t-96)/1.5,(102.5-t)/1.5)))
}

// === SOUNDTRACK (104 s @ 32 kHz stereo, strict D Dorian, -17.2 LUFS) ===
let SR=32000,ep=M.exp,au=new AudioBuffer({sampleRate:SR,length:SR*DUR,numberOfChannels:2})
for(let ch=0;ch<2;ch++){
 let E=au.getChannelData(ch)
 let tone=(t0,m,amp,dec,tm)=>{
  let i0=t0*SR|0,n=M.min(E.length-i0,(tm==3?800:dec*5.5*SR)|0);if(n<=0||i0<0)return
  let w=(tm==3?(m?4699:3520):440*2**((m-69)/12))*TAU/SR*(ch?.9995:1.0005)
  let cw=cos(w),sw=sin(w),s=0,c=1,e=1,er=ep(-1/(dec*SR))
  for(let i=0;i<n;i++){
   let y
   if(tm==3)y=ep(-i/34)*(.6*sin(i*w)+.4*(M.random()*2-1))+(i>84?ep(-(i-84)/46)*.7*sin((i-84)*1.5*w):0)
   else{let s2=2*s*c,s3=s*(3-4*s*s),e2=e*e;y=e*cl(i/(tm==2?7e3:110))*(tm==2?(s+.38*s2+.12*s3)*cl((n-i)/9e3):s+.3*s2*e2+.12*s3*e2*e2);let q=s*cw+c*sw;c=c*cw-s*sw;s=q;e*=er}
   E[i0+i]+=amp*y
  }
 }
 for(let w=0;w<12;w++)for(let c=0;c<3;c++)tone(1.5+w*.96+.08+c*.14,1,.12*(ch?.75:1),1,3)
 let lb=0
 for(let s=1;s<=NPH;s++){
  let bi=phTab[s]+.5|0
  if(bi>lb){lb=bi;let tt=s/300,amp=(tt<28?.13:.09)*(tt<92?1:1-sm(92,102.5,tt));if(amp>.005)tone(tt,bi&1,amp*(ch==(bi&1)?.95:.65),1,3);if(tt>=14&&tt<28)tone(tt,[50,57,62][bi%3],.13,2.2,0)}
 }
 let sc=n=>'023579:'.charCodeAt(n%7)-48+12*(n/7|0),cs='02424635768:46824668:024'
 for(let bar=0;bar<50;bar++){
  let bt=bar*2,c=k=>cs.charCodeAt(((bar>>1)&7)*3+k)-48
  if(bar%2==0&&bar<48){let lv=bar<10?.08:.11;tone(bt,38+sc(c(0)),lv,3.2,2);if(bar>=10)tone(bt,38+sc(c(2)),lv*.65,3.2,2)}
  if(bar>=10&&bar<48)for(let st=0;st<8;st++)if(bar<45||st<4)tone(bt+st*.25,50+sc(c(+'02120210'[st])+(st%4==3?7:0)),.095*((st&1)==ch?1:.55)*(st?.85:1.15),1.15,0)
  if(bar>=22&&bar<46){let pn=ch?.95:.55;tone(bt+.5,62+sc(+'46764234'[bar&7]),.078*pn,1.8,0);if(bar>=30&&bar<44)tone(bt+1.25,62+sc(c(2)+7),.06*(1.4-pn),1.4,0)}
 }
 [38,50,57,62].map((m,k)=>tone(96,m,.11-k*.02,4,k?0:2))
 for(i=0;i<E.length;i++)E[i]=.74*M.tanh(1.5*(E[i]+.24*(E[i-7600-ch*1100]||0)+.12*(E[i-15400+ch*900]||0)))*cl(i/1200)*cl((E.length-i)/64000)
}

window.cv=C;window.gl=g;window.fr=fr;window.audio=au;if(window.CAP)return //DEV
let ac=new AudioContext(),menu=()=>{
 P.style.top='';P.innerHTML='ESCAPEMENT<br><br><small>CLICK TO PLAY</small>';P.style.opacity=1
 onclick=async()=>{
  onclick=null;D.body.requestFullscreen()
  const due=FRAME_PACER()
  let src=ac.createBufferSource();src.buffer=au;src.connect(ac.destination)
  await ac.resume();src.start()
  let s=performance.now(),loop=n=>{
   let x=M.max(0,(n-s)/1000)
   if(due(n)||x>=DUR)fr(x)
   if(x<DUR)requestAnimationFrame(loop);else menu()
  }
  requestAnimationFrame(loop)
 }
}
fr(0);menu()
})()