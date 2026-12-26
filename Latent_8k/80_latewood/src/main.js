(async()=>{
let D=document,M=Math,S0=SCENE_SRC,W,H,F=36160,X=3553,i,j,k,t,p,h=7
D.body.innerHTML='<style>body{background:#000;color:#fff;font:4vw Georgia;text-align:center}canvas,div{position:fixed;inset:0;width:100%;height:100%;object-fit:contain}div{top:70vh;transition:opacity 2s}</style><canvas id=C></canvas><div id=P>LATEWOOD<br><a id=720>720p</a> <a id=1080>1080p</a> <a id=1440>1440p'
if(window.CAP)H=CAPH;else //DEV
H=await new Promise(r=>P.onclick=e=>{D.body.requestFullscreen();P.style.cursor='none';P.innerHTML='GROWING';setTimeout(r,99,e.target.id)})
C.height=H;C.width=W=H*16/9
let g=C.getContext('webgl2',{antialias:false}),q=[],T=[],fb=[],r,G
g.getExtension('EXT_color_buffer_float')
let t00=performance.now() //DEV
for(i=0;i<8;i++){
 p=q[i]=g.createProgram()
 ;[i?'void main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}':'#define PASS -1\n'+S0,'#define PASS '+i+'\n'+S0].map((c,k)=>{
  let h=g.createShader(35633-k);g.shaderSource(h,'#version 300 es\n'+c);g.compileShader(h);g.attachShader(p,h)
 })
 g.linkProgram(p)
}
for(i=0;i<8;i++)if(!g.getProgramParameter(q[i],35714))console.error(i,g.getProgramInfoLog(q[i]),g.getAttachedShaders(q[i]).map(h=>g.getShaderInfoLog(h)).join('|')),window.bad=1 //DEV
if(window.bad)throw Error('shader') //DEV
console.log('compile',performance.now()-t00|0,'ms') //DEV

// the tree: a skeleton that grows towards free space in the crown (Runions and others, 2007)
// G holds x y z thickness of every node, and from U: parent, length of bark, the list of thin nodes
let s=7,U=1<<18,Q=[],V,n=0,L=0,x,y,z,b,c,d,e,node=(x,y,z,p)=>{G.set([x,y,z],n);G[U+n]=p;n+=4}
G=new Float32Array(1<<22)
r=()=>(s=s*16807%2147483647)/2147483647
t00=performance.now() //DEV
for(i=0;i<13;i++)node(.12*M.sin(i*.35),1.1+i*.14,.1*M.cos(i*.3)-.1,i&&n-4)
// masses of leaves, each a cloud of places to reach
for(i=0;i<90;i++){
 x=r()*6.283;y=r();z=M.sqrt(1-y*y)*(4.4+3.6*r())
 b=M.cos(x)*z;c=3.4+y*(.7+.3*r())*8.5+r()*1.5;d=M.sin(x)*z;e=.9+r()*.9
 for(j=0;j<300;){
  x=r()*2-1;y=r()*2-1;z=r()*2-1
  if(M.hypot(x,y,z)<1)Q.push([b+x*e,c+y*e,d+z*e,9e9]),j++
 }
}
for(e=0;Q[0];e=c){
 V={};c=n
 Q=Q.filter(q=>{
  let [x,y,z,D,I]=q,i=e,d
  for(;i<c;i+=4)d=(x-G[i])**2+(y-G[i+1])**2+(z-G[i+2])**2,d<D&&(D=d,I=i)
  q[3]=D;q[4]=I
  if(D>.05)return V[I]=(V[I]||[0,0,0]).map((v,j)=>v+(q[j]-G[I+j])/M.sqrt(D))
 })
 for(i in V){
  i=+i
  // keep some of the old direction, so that branches are not zigzags
  b=M.hypot(...V[i])+1e-3
  b=V[i].map((v,j)=>v/b+(G[i+j]-G[G[U+i]+j])*5+(r()-.5)*.7+.45*M.sin(G[i+(j+1)%3]*2.7+j))
  d=.13/M.hypot(...b)
  node(G[i]+b[0]*d,G[i+1]+b[1]*d,G[i+2]+b[2]*d,i)
 }
}
// thickness: cross-sections add up towards the root
for(i=n;i-=4;)G[G[U+i]+3]+=G[i+3]||=1
for(i=0;i<n;i+=4){
 G[U+i+1]=G[U+G[U+i]+1]+.13
 G[i+3]=.0035*M.sqrt(G[i+3])
 if(G[i+3]<.011)G[U+L++*4+2]=i
}
console.log('tree',n,'nodes',L,'with leaves, trunk',G[3],performance.now()-t00|0,'ms') //DEV

let u,R=[],flip,
// the textures, and a framebuffer for each: 0 noise, 1 tree, 2 waves, 3 colour, 4 normal and distance, 5 mirror image, 6 new frame, 7 8 history, 9 sun depth, 10 sky depth, 11 sky, 12 depth
sz=i=>(i=[2048,1024,1024,1.5,1.5,2,1.5,1,1,8192,3072,512,1.5][i]||1)<9?[W/i|0,H/i|0]:[i,i],
l=n=>g.getUniformLocation(p,n),
use=(i,n,z=n,x=0,y=0)=>{
 if(window.tq)tq(i+':'+n+(i?'':'m'+R[28])) //DEV
 g.useProgram(p=q[i]);g.bindFramebuffer(F,fb[n]);z=sz(z);g.viewport(x,y,...z);g.scissor(x,y,...z);[R[1],R[2]]=z
 g.uniform4fv(l('R'),R)
 g.uniform1iv(l('B'),[0,1,2,3,4,5,6,h,8,9,10,11].map(x=>x==n||!i&&x>2?1:x+1))
},
full=(i,n)=>{
 use(i,n)
 g.disable(2929);g.drawArrays(4,0,3);g.enable(2929)
 if(n>=0)g.activeTexture(33985+n),g.generateMipmap(X)
},
inst=(k,y,z,n,v,m)=>{
 if(window.tq&&R[28]<2)tq('  inst'+k+' m'+R[28]+(k==2?' L'+z:'')) //DEV
 g.uniform4fv(l('R[8]'),[k,y,z,n]);g.drawArraysInstanced(4,0,v,m)
},
// mode 0 view, 1 mirror, 2 sun, from 3 one piece of sky
scene=(m,...a)=>{
 R[28]=m;use(0,...a)
 g.clear(16640)
 inst(0,1,0,6,36,n/4-1)
 inst(0,1,0,28,168,1500);inst(0,2,L,3,18,6e4)
 inst(1,m<3?1:2.2,L,2,36,m<3?26e4:5e4)
 if(m<3)[.014,.035,.1,.32].map((x,i)=>(m-1?i+m<4:i>1)&&inst(2,x,i,1,30,36e4))
 if(m<2)inst(3,1,0,1200,1200*700*6,1),inst(4,1+m/2,0,500>>m,6,15e5>>m),inst(4,2+m/2,3e3,60>>m,6,13e5>>m)
 if(m<1)inst(5,1,0,1,6,1e5)
},
// ten shots of twelve seconds, a letter for every number, packed by shotgen.mjs from the table below:
// camera x y z, change per second, target x y z, zoom, season, season per second, sun azimuth, sun elevation, cloud, mist, aperture, exposure
//S 4,.96,48,0,.01,-.25,4.5,6.4,0,2.3,.08,.0025,2.88,.06,-.9,.004,0,1.3
//S -4.5,5.28,2.2,0,0,.03,-6,5.6,3,2,.32,.045,-1.8,.5,.05,.001,.016,1.1
//S -18,2.16,1.1,.1,.02,0,-.5,5,-6,1.7,.88,.0025,2.76,.5,.1,.001,0,1.1
//S -3.5,2.4,-3,.12,0,-.08,1,8.5,2,1.1,1.3,.0025,1.05,.76,0,.001,0,1.6
//S 8,2.4,-7.7,-.1,0,0,-6,5,15,1.4,1.5,.0025,-.72,.1,.15,.002,0,1.8
//S 16,2.16,-8.8,.1,.02,0,3,5,5,1.7,1.85,.045,0,.4,.1,.001,0,1.1
//S -2,2.5,-3.6,.05,0,-.05,0,2,0,1.6,2.75,.0025,1.05,.36,.15,.003,.004,1.2
//S -15,2.6,-13,.25,.02,0,1,5,2,1.7,2.8,.0025,.72,.1,-.05,.02,0,1.1
//S -1.5,2.5,-4.2,-.05,0,-.05,0,2.4,0,1.6,3.17,.0275,5.2,.3,.75,.006,.002,2
//S 4,1,45,0,.06,.25,4.5,6.4,0,2.3,3.7,.0025,3.36,.06,-.9,.004,0,1.3
S='XX|PQ7YpP~QQhS>XP]G|RPPSDlSxTbAiQRX[,bQZRPOiJr[QgiRRP[IdM]PHR{RfaQYvPRPaadIFPPDi_lcQJUSTPbpbHZRPViUrgbPdRRP[LeMUPKPZPprQYbSVR]2fDiRPRiRrsQVUOxP[MeLKPKP]Ppx[{__]QdXXyPViYpP~~QlS>XP]',
a=i=>(window.SHOTS?SHOTS[j][i]: //DEV
a=i=>( //REL
(S.charCodeAt(j*18+i)-80)*[.5,.12,1.1,.01,.01,.01,.5,.2,1,.05,.08,.0025,.12,.02,.05,.0005,.002,.1][i]),
cam=x=>{
 j=x/12|0;x%=12;b=M.cos(a(13));c=[0,1,2].map(i=>a(i)+a(i+3)*x)
 return [...c,a(11),...c.map((x,i)=>a(i+6)-x),a(9),M.sin(a(12))*b,M.sin(a(13)),M.cos(a(12))*b,a(14),a(10)+a(11)*x,a(15),a(16),a(17)]
},
fr=x=>{
 if(j!=(x/12|0)|!u)k=0,u=0
 d=u;u=cam(x);k++
 R=[x,0,0,k,...u,...d||u]
 full(6,2);full(1,11)
 scene(2,9)
 for(i=k<2?36:1;i--;d=(k+i)%36,scene(3+d,10,11,d%6*512,(d/6|0)*512));
 // the lake sees the world from below
 flip=_=>{R[5]*=-1;R[9]*=-1}
 flip();scene(1,3,5);full(2,5);flip()
 scene(0,3,6);full(2,6)
 full(3,15-h);h=15-h;full(4,-1)
}
// the score, 32 kHz stereo: one struck voice plays bass, strings, figures and melody
let N=n=>new AudioBuffer({length:n*32e3,sampleRate:32e3,numberOfChannels:2}),au=N(120),ir=N(4),
// a table of the sine, five times faster than the function
w=new Float32Array(65536).map((x,i)=>M.sin(i/10430)),
// start, step of the scale, level, decay and attack in samples
Z=(t,n,v,d,o)=>{
 let x,y,z,b,e,k // local, or every number is boxed
 n=89.4*2**([0,2,4,5,7,9,11][n%7]/12+(n/7|0))
 for(z=0;z<2;z++)for(e=au.getChannelData(z),k=0,b=v,x=1e4;k<4*d&&k+t*32e3<e.length;k++)y=n*k*(1+z*.002),e[t*32e3+k|0]+=b*w[y+x*w[4*y&65535]&65535]*M.min(1,k/o),b-=b/d,x-=x/2e3
}
for(i=0;i<20;i++){
 c=+'53040323145312345340'[i]
 Z(i*6,c,.3,5e4,99)
 for(j=0;j<3;j++)
  Z(i*6,c+7+j*2,.15,9e4,6e4),
  Z(i*6+j+(j>0),+'254320247641246753464532357643254320135421032146542320143200'[i*3+j]+14,.3,4e4,60)
  for(j=0;j<12;j++)Z(i*6+j/2+r()*.02,c+7+ +'047997'[j%6],.15*M.sin(i/7+.1),2e4,40)
}
console.log('notes',performance.now()-t00|0) //DEV
// wind, and the echo of the valley
for(z=0;z<2;z++){
 e=au.getChannelData(z);b=d=0
 for(i=0;i<120*32e3;i++)c=.03,d+=c*b,b+=c*(r()-.5-d-.4*b),e[i]+=b*.2
 e=ir.getChannelData(z)
 for(i=0;i<128e3;i++)e[i]=(r()-.5)*M.exp(-i/2e4)
 e[0]=30
}
console.log('wind',performance.now()-t00|0) //DEV
g.enable(2929);g.enable(3089)
 for(i=13;i--;){
  let z=i==9|i==10|i==12,y=i==1|i==4
  g.activeTexture(33985+i);g.bindTexture(X,T[i]=g.createTexture())
  g.texStorage2D(X,z?1:8,z?36012:y?34836:34842,...sz(i))
  g.texParameteri(X,10240,z|y?9728:9729)
  g.texParameteri(X,10241,z|y?9728:9987)
  if(i>2)g.texParameteri(X,10242,33071),g.texParameteri(X,10243,33071)
  g.bindFramebuffer(F,fb[i]=g.createFramebuffer())
  g.framebufferTexture2D(F,z?36096:36064,X,T[i],0)
  if(i==3)g.framebufferTexture2D(F,36065,X,T[4],0),g.framebufferTexture2D(F,36096,X,T[12],0),g.drawBuffers([36064,36065])
 }
g.activeTexture(33986);g.texSubImage2D(X,0,0,0,1024,1024,6408,5126,G)
R=[...Array(44)].fill(0);full(5,0)
// a cube of cells for the clouds
g.activeTexture(33984);g.bindTexture(32879,x=g.createTexture());g.texStorage3D(32879,1,32856,128,128,128)
g.texParameteri(32879,10241,9729)
g.bindFramebuffer(F,fb[1])
for(i=128;i--;g.drawArrays(4,0,3))R[32]=i,use(7,1),g.framebufferTextureLayer(F,36064,x,0,i)

console.log('textures',performance.now()-t00|0) //DEV
window.FB=fb;window.fr=fr;window.cv=C;window.gl=g;window.audio=au;window.ir=ir //DEV
if(window.CAP)return //DEV
let o=new AudioContext({sampleRate:32e3}),due=0,loop=now=>{
 x=(now-s)/1e3
 // sixty pictures a second at most
 if(now>due){
  due=M.max(due,now-16)+16.6
  fr(x)
  if(k<2)P.innerHTML=j?'CLAUDE OPUS 5.6<br>LATENT 2026':'LATEWOOD'
  P.style.opacity=+(x%111>2&x%111<9)
 }
 x<120?requestAnimationFrame(loop):location.reload()
}
b=o.createBufferSource();c=o.createConvolver()
b.buffer=au;c.buffer=ir;b.connect(c).connect(o.destination)
await o.resume();b.start();s=performance.now();loop(s)
})()
