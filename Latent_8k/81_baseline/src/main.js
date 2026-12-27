(()=>{
let M=Math,D=document,C=D.createElement('canvas'),g=C.getContext('webgl2'),P=D.createElement('div'),H=+location.hash.slice(1)||1440,
W=H*16/9|0,h=4096,T=3553,F=36160,f=g.createFramebuffer(),p=g.createProgram(),v=[],i,j,k,b,x,y,z,t
if(window.CAP)W=CAPW,H=CAPH //DEV
D.body.style='margin:0;background:black;display:grid;place-items:center;height:100vh;color:white;overflow:hidden'
D.body.append(C,P)
C.style='width:min(100vw,177.77vh)'
P.style='position:absolute;text-shadow:0 1px 5px #14233a;font:1.6vw Arial;letter-spacing:.55em;text-align:center'
C.width=W;C.height=H
for(i=0;i<2;i++){
 let a=g.createShader(35633-i)
 g.shaderSource(a,'#version 300 es\n'+(i?'uniform highp sampler2DShadow B;\n':'#define VERTEX\n')+SCENE_SRC)
 g.compileShader(a);g.attachShader(p,a)
 if(!g.getShaderParameter(a,35713))console.error(g.getShaderInfoLog(a)) //DEV
}
g.linkProgram(p);g.flush()
// surface of revolution between rings perpendicular to a segment
let part=-1,pipe=(a,b,r,s=r,n=8,col=1)=>{
 let [X,Y,Z]=b.map((x,i)=>x-a[i]),u=M.atan2(Z,X),c=M.cos(u),d=M.sin(u),l=M.hypot(X,Z,Y)||1,e=Y/l||(!X&&!Z?1:0),m=M.hypot(X,Z)/l
 for(let j=0;j<n;j++)for(let i of [0,1,2,2,1,3]){
  let [x,y,z]=i&1?b:a,t=(j+(i>>1)+(n==4?.5:0))*6.283185307/n,w=i&1?s:r,h=w*M.sin(t),k=w*M.cos(t)
  v.push(x+c*k*e-d*h,y-k*m,z+d*k*e+c*h,part,col)
 }
},ring=(y,r,Y,R,n=64,c=1,x=0)=>pipe([x,y,0],[x,Y,0],r,R,n,c)
ring(0,4,.2,4,48,.5);ring(.2,4,.24,2.1,48,.6);ring(.24,2.1,.24,0,48,.48);part=0;ring(.24,2.1,2,1.8)
// steps around the bearing and a concrete skirt
for(i=0;i<4;i++)ring(.23+i*.15,2.24-i*.03,.3+i*.15,2.24-i*.03,48,.67)
ring(2,1.8,2.2,1.85,64,.18)
ring(.52,2.2,.53,2.07,48,.55)
// small equipment bays on concrete
for(i of [-1,1]){
 for(j=0;j<3;j++){
  x=i*(2.15+j*.53)
  pipe([x,.21,0],[x,1.57,0],.37,.37,4,.72)
  pipe([x,1.57,0],[x,1.58,0],.37,0,4,.37)
 }
}
part=1
ring(2.2,1.85,2.7,3.36);ring(2.7,3.36,3.29,3.36);ring(3.29,3.36,3.3,0,64,.55)
for(i of [-1,1]){
 ring(3.21,1.36,7.26,1.18,4,1,i*1.97)
 ring(7.26,1.18,7.27,0,4,.85,i*1.97)
 for(j of [-1,1]){
  let x=i*2.86
  pipe([x,3,j*.93],[x,6.6,j*.79],.085)
  for(k=0;k<8;k++)pipe([x,3.8+k*.135,j*.66],[x+.16*i,3.8+k*.135,j*.66],.05,.05,4,.35)
 }
 for(j=0;j<4;j++)pipe([i*(2.7+j*.07),7,0],[i*(2.78+j*.07),7,0],.86-j*.14,.83-j*.14,32,j%2?.88:.2)
 pipe([i*1.4,7,0],[i*2.7,7,0],1.16,1.16,32)
 pipe([i*2.7,7,0],[i*2.71,7,0],1.16,0,32,.7)
}
// guard rail, recessed hatches and fasteners
for(i of [-1,1]){
 // paired cable conduits and clips around the fork
 for(k=0;k<3;k++){
  let a
  for(j=0;j<13;j++){
   let t=j*.218,b=[i*(2.49-.07*j/12),5.98+.13*k-2.4*M.sin(t),-.96-.26*M.cos(t)-.05*k]
   if(a)pipe(a,b,.039,.039,6,.22)
   if(j%4==0)pipe(b,[1.95*i,b[1],b[2]+.5],.062,.062,6,.52)
   a=b
  }
 }
 for(j=0;j<7;j++){
  x=2.97-j*.033;y=3.45+j*.43
  pipe([x*i,y,-.44],[x*i,y,.44],.043,.043,4,.27)
 }
 for(j of [-1,1]){
  pipe([i*3,3.26,j*.46],[i*2.79,6,j*.46],.045,.045,8,-1)
  for(k=0;k<12;k++){
   let c=M.cos(k*.524),d=M.sin(k*.524)
   pipe([i*2.66,7+c,d],[i*2.79,7+c,d],.06,.06,6,.22)
  }
 }
}
// walkway, access ladder and cabinets
for(i=0;i<24;i++){
 let a=i*M.PI/12,c=M.cos(a),d=M.sin(a)
 if(i!=6){
  pipe([3.28*c,3.3,3.28*d],[3.28*c,4.35,3.28*d],.026,.026,6,.45)
  if(i!=5)for(j of [3.78,4.35])pipe([3.28*c,j,3.28*d],[3.28*M.cos(a+.262),j,3.28*M.sin(a+.262)],.029,.029,6,j==4.35?-1:.55)
 }
}
for(i of [-1,1]){
 pipe([i*.35,.14,3.39],[i*.35,4.36,3.39],.048,.048,6,-1)
 pipe([i*.35,3.3,3.39],[i*.35,3.3,3.15],.048)
 for(j=0;j<2;j++){
  x=i*(.55+1.14*j)
  pipe([x,3.35,-1.96],[x,4.85,-1.96],.78,.78,4,.72)
  pipe([x,4.85,-1.96],[x,4.86,-1.96],.78,0,4,.53)
 }
}
for(i=0;i<10;i++)pipe([-.35,.4+i*.3,3.39],[.35,.4+i*.3,3.39],.033,.033,6,.55)
ring(2.83,3.37,2.9,3.37,96,.23)
ring(3.21,3.39,3.28,3.39,96,.4)
part=2
ring(-2,1.92,1.8,1.92,4)
ring(1.95,.49,2.05,.49,48,.25);ring(2.05,.49,2.05,0,48,.13);ring(2.04,.2,2.085,.2,32,.76)
ring(-2,1.92,-2.01,0,4,.7)
for(i of [-1,1])for(j=0;j<11;j++)pipe([-1,-1.7+j*.12,1.36*i],[1,-1.7+j*.12,1.36*i],.05,.05,4,.32)
ring(1.8,2,3.12,6,48)
ring(3.12,6,3.8,6,144)
for(i=0;i<48;i++){
 let a=i*M.PI/24,c=M.cos(a),d=M.sin(a)
 pipe([6*c,3.12,6*d],[6*c,3.83,6*d],.033,.033,4,.6)
 pipe([2*c,1.8,2*d],[6*c,3.12,6*d],.06,.06,4,.9)
}
for(i of [3.13,3.76])ring(i,6.03,i+.047,6.03,144,.68)
ring(3.8,6,3.88,6,144,.2)
ring(6.5,.4,7.15,.42,24);
for(i=0;i<8;i++){
 x=.42*M.sin(i*.7854);z=.42*M.cos(i*.7854)
 pipe([x,6.53,z],[x,7.14,z],.021,.021,6,.37)
}ring(6.52,.42,6.6,.42,24,.24);ring(7.13,.45,7.17,.45,24,.4);ring(6.5,.4,6.45,0,24,.25);ring(7.15,.42,7.16,0,24)
for(i of [-1,1])for(j of [-1,1]){
 let a=[4.2*i,3.85,4.2*j],b=[3*i,5.86,3*j],c=[1.6*i,6.8,1.6*j],d=[.25*i,7,.25*j],e=[2.6*i,5.3,2.6*j],f=[2.45*i,2.5,2.45*j]
 for(let [x,y] of [[a,b],[b,c],[c,d],[d,e],[e,b],[e,a],[f,e],[e,c]]){
  pipe(x,y,.047,.047,96)
  pipe(x,x.map((n,k)=>n*.94+y[k]*.06),.064,.064,48,.35)
 }
 pipe(f,[2.45*i,2.78,2.45*j],.15,.135,8,.27)
 pipe([2.45*i,2.78,2.45*j],[2.45*i,2.81,2.45*j],.135,0,8,.65)
}
part=3
for(i=1;i<=24;i++)ring(2+(i-1)**2/307.2,(i-1)/4,2+i*i/307.2,i/4,144)
g.bindBuffer(34962,g.createBuffer())
g.bufferData(34962,new Float32Array(v),35044)
for(i=0;i<2;i++)g.enableVertexAttribArray(i),g.vertexAttribPointer(i,3-i,5126,false,20,12*i)
let shadow=g.createTexture()
g.bindTexture(T,shadow);g.texStorage2D(T,1,33190,h,h*2)
g.texParameteri(T,10243,33071);g.texParameteri(T,10242,33071);g.texParameteri(T,34892,34894);g.texParameteri(T,10241,9729)
g.bindFramebuffer(F,f);g.framebufferTexture2D(F,36096,T,shadow,0)
g.activeTexture(33985);g.bindTexture(T,g.createTexture())
g.texImage2D(T,0,33321,256,256,0,6403,5121,new Uint8Array(65536).map((_,i)=>M.sin(i*i)*1e6))
g.generateMipmap(T);g.texParameteri(T,10241,9987)
let image=g.createTexture(),screen=g.createFramebuffer(),depth=g.createRenderbuffer(),w=2*W,l=2*H
g.getExtension("EXT_color_buffer_float")
g.activeTexture(33986);g.bindTexture(T,image);g.texStorage2D(T,8,34842,w,l);g.texParameteri(T,10241,9987)
g.texParameteri(T,10242,33071);g.texParameteri(T,10243,33071)
g.bindFramebuffer(F,screen);g.framebufferTexture2D(F,36064,T,image,0)
g.bindRenderbuffer(36161,depth);g.renderbufferStorage(36161,33190,w,l)
g.framebufferRenderbuffer(F,36096,36161,depth)
g.useProgram(p)
if(!g.getProgramParameter(p,35714))console.error(g.getProgramInfoLog(p)) //DEV
g.uniform1iv(g.getUniformLocation(p,'A'),[1,2])
let R=g.getUniformLocation(p,'R'),fr=t=>{
 g.activeTexture(33986);g.bindTexture(T,null);g.enable(2929)
 for(let m of t>=61?[0]:[1,3,0]){
  g.bindFramebuffer(F,m?f:screen);g.viewport(0,m==3?h:0,m?h:w,m?h:l)
  if(m!=3)g.clear(256);g.uniform4f(R,t,w,l,m)
  g.activeTexture(33984);g.bindTexture(T,m?null:shadow)
  g.drawArraysInstanced(4,0,v.length/5,m==3?1:36)
  if(m<2)g.uniform4f(R,t,w,l,m+5),g.drawArraysInstanced(5,0,3074,1536)
  if(!m)g.depthFunc(515),g.uniform4f(R,t,w,l,2),g.drawArrays(4,0,3),g.depthFunc(513)
 }
 g.bindFramebuffer(F,null);g.viewport(0,0,W,H);g.disable(2929)
 g.activeTexture(33986);g.bindTexture(T,image);g.generateMipmap(T)
 g.uniform4f(R,t,W,H,4);g.drawArrays(4,0,3)
 if(t<8||t>=96)P.innerHTML=t<8?'BASELINE':'<small>LATENT 81 / ASTRA (GPT-6.3)</small>'
 P.style.top=t<8?'12%':'17%'
 P.style.opacity=M.max(0,M.min(1,t-1,7-t),M.min(1,t-97,103-t))
}
// synth
let table=new Float32Array(65536).map((_,i)=>M.sin(i/10430.38)),au=new AudioBuffer({sampleRate:32000,length:3328000,numberOfChannels:2})
// Only A C D E G. Two sequencers converge at bar 45.
for(z=0;z<2;z++){
 let E=au.getChannelData(z),seed=71+z,note=(t,n,a,d,b=1,q=0)=>{
  let w=.00019635*55*2**(n/12),f=x=>table[x*10430.38&65535],h=0,l=0
  for(let i=0;i<d*6&&t*32000+i<E.length;i++){
   let x=i*w,u=i/d,m=M.exp(-u),y
   if(q>0){
    seed=seed*16807%2147483647
    h+=q*(seed/1073741824-1-h)
    y=h-l;l+=.42*y
    if(q<.5)y+=.26*f(x-6*m*m)*m
   }else if(q<0)y=(f(x+.33*f(x*2.002))+f(x*(1.003-.006*z))+f(x*2.001)*.32)*M.min(1,i/8800)
   else y=f(x+(b*m*m)*(b<0?1:f(x*2.002+1)))+.19*f(x*3)*m
   E[i+M.round(t*32000)]+=a*M.min(i/90,1)*m*y
  }
 },scale=n=>[0,3,5,7,10][n%5]+12*(n/5|0)
 for(i=0;i<51;i++){
  t=2*i
  let root=+'03243024'[i>>1&7],a=i>=4&&i<20||i>=36&&i<48,lock=M.min(1,M.max(0,(88-t)/8))
  if(i>=8&&i<48&&i%2==0){
   for(j of [0,2,4])note(t,12+scale(root+j),i<20?.021:.042,52000,1,-1)
  }
  for(j=0;j<2;j++)for(k=0;k<4;k++){
   let n=+'0241324013420132'[i%4*4+k],late=j*.125*lock
   if(i<2&&k%2||i>=20&&i<36&&k>0||i>47&&k>50-i||i==43&&k>0)continue
   if(i>=20&&i<36)n=+'2431043214356420'[i-20]
   else if(i>=44)n=+'0420310242013000'[i%4*4+k]
   else if(j)n=4-n
   note(t+[0,.375,.875,1.25][k]+late,24+scale(n)+(j&&i<44?12:0),(z==j?.138:.042)*(k==0?1:.73),a?3000:12300,1.25+.8*M.sin(i*.62))
  }
  if(a&&i!=43){
   for(j of [0,.75,1.125,1.75])note(t+j,scale(root)-(root>=3?12:0)+(j==1.75?12:0),.26,5100,1.1)
   for(j=0;j<16;j++){
    if(j%8==4)note(t+j/8,21,.29,1700,1,.41)
    if(i>7&&j%2)note(t+j/8,1,j%4==3?.086:.045,j%4==3?730:210,1,.97)
   }
   if(i>=14)for(j of i%2?[0,.625,1.125,1.75]:[0,.875,1.5])note(t+j,0,.4,3450,-25)
  }
  if(i>=24&&i<36)for(j=0;j<6;j++)note(t+j/3,scale(root+j%3*2),.077,8200,.5)
 }
 for(i=0;i<E.length;i++)E[i]=.98*M.tanh(1.36*E[i]+.37*(E[i-12000-z*2100]||0))*M.min(1,(E.length-i)/50000)
}
window.cv=C;window.gl=g;window.fr=fr;window.audio=au;if(window.CAP)return //DEV
let o=new AudioContext(),menu=()=>{
 P.style.top='';P.innerHTML='BASELINE<br><br><span style="font-size:45%;letter-spacing:.52em">CLICK TO PLAY</span>';P.style.opacity=1
 onclick=async()=>{
  onclick=null;D.body.requestFullscreen()
  const due=FRAME_PACER()
  let b=o.createBufferSource()
  b.buffer=au;b.connect(o.destination)
  await o.resume();b.start()
  let s=performance.now(),loop=n=>{
   let x=M.max(0,(n-s)/1000)
   if(due(n)||x>=104)fr(x)
   if(x<104)requestAnimationFrame(loop);else menu()
  }
  requestAnimationFrame(loop)
 }
}
fr(0);menu()
})()
