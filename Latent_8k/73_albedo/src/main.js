(async()=>{
let D=document,M=Math,W=2560,H=1440,N=120,F=36160,X=3553,i,t,k=0
if(window.CAPW){W=CAPW;H=CAPH} //DEV
D.body.innerHTML=`<style>*{margin:0}body{background:#000;color:#fff;font:1.5vw Georgia;letter-spacing:.4em;overflow:hidden}canvas,div{position:fixed;width:100%;height:100%;object-fit:contain}div{top:-9vh;display:grid;place-content:end center;text-align:center;transition:opacity 1.5s;text-shadow:0 0 2vw #0006}b{font:200 6vw Georgia;letter-spacing:.3em}</style><canvas id=C width=${W} height=${H}></canvas><div id=P><b>ALBEDO</b><p>WAIT`
await new Promise(r=>setTimeout(r,50))
let g=C.getContext('webgl2'),q=[],T=[],f=g.createFramebuffer()
g.getExtension('EXT_color_buffer_float')
g.getExtension('OES_texture_float_linear')
g.bindFramebuffer(F,f)
for(i=0;i<6;i++){
 let p=q[i]=g.createProgram()
 let t0=performance.now() //DEV
 ;['void main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}','#define PASS '+i+'\n'+SCENE_SRC].map((c,k)=>{
  let h=g.createShader(35633-k);g.shaderSource(h,'#version 300 es\n'+c);g.compileShader(h);g.attachShader(p,h)
  if(!g.getShaderParameter(h,35713))console.error(i,g.getShaderInfoLog(h)) //DEV
 })
 g.linkProgram(p)
 if(!g.getProgramParameter(p,35714))console.error(i,g.getProgramInfoLog(p)) //DEV
 console.log('pass',i,performance.now()-t0|0,'ms') //DEV
}
// texture 0 terrain, 1 new samples, 2 and 3 history, 4 waves, 5 noise
let u,o,wide=(n,W)=>[4096,W/1.5|0,W,W,1024,2048,W][n],alloc=i=>{
 g.activeTexture(33984+i);g.bindTexture(X,T[i]=g.createTexture())
 g.texStorage2D(X,8,i?34842:34836,wide(i,W),wide(i,H))
 g.texParameteri(X,10241,9987)
 if(i%4&&i<5)g.texParameteri(X,10242,33071),g.texParameteri(X,10243,33071)
},draw=(p,n)=>{
 let w=wide(n,W),h=wide(n,H)
 g.useProgram(q[p]);g.bindFramebuffer(F,n<6?f:null)
 if(n<6)g.framebufferTexture2D(F,36064,X,T[n],0)
 g.viewport(0,0,w,h)
 g.uniform4fv(g.getUniformLocation(q[p],'R'),[t,w,h,k,...u,...o])
 g.uniform1iv(g.getUniformLocation(q[p],'B'),[0,n==1?0:1,k&1?2:3,k&1?3:2,4,5].map(x=>x==n?0:x))
 g.drawArrays(4,0,3)
 g.activeTexture(33984+n);if(n<6&&n!=1)g.generateMipmap(X)
}
// x y z yaw pitch | change per second | zoom, sun azimuth, sun elevation, haze, light, fog
let S=[
[7840,173.5,131e2,3.,-.07, .4,.02,-1.2,0,0, 1.4,2.79,.1,4,12,.67],
[143e2,900,205e2,2.95,-.18, 0,0,-40,.008,0, 1.4,2.2,.14,3,10,60],
[87e2,55,126e2,2.95,-.24, 1,-1,-12,.006,.003, 1.4,2.85,.09,2,11,12],
[272e2,1.5,8e3,.08,-.04, .5,0,.3,-.012,0, 1.4,2.95,.09,3,12,8],
[0,.9,14,-.1,.13, 0,0,1,.02,0, 1.,0,.5,1,12],
[-1,1.7,33,-.75,.35, -.15,0,.6,.06,-.01, 1.,0,.5,1,10],
[2012,.8,205e2,1.45,-.1, 1.5,0,0,0,0, 1.35,1.6,.04,3,9,2],
[25e2,1.5,2e4,1.2,-.85, 1,0,.3,.02,.045, 1.25,1.6,.03,3,13,1.5],
[23e3,1.5,19e3,2.5,.14, .5,0,-1,-.01,.005, .95,3.6,.35,1,2.,10],
[27950,2.,18450,4.55,.2, -1.2,0,0,.012,.018, .8,-.9,.5,1,1.8,10]]
let cam=x=>{
 let j=M.min(9,x/12|0),a=S[j],l=x-j*12,c=i=>a[i]+a[i+5]*l,y=c(3),p=c(4)
 return [c(0),c(1),c(2),j,M.cos(y),0,-M.sin(y),a[10],-M.sin(y)*M.sin(p),M.cos(p),-M.cos(y)*M.sin(p),a[13],M.sin(y)*M.cos(p),M.sin(p),M.cos(y)*M.cos(p),a[15],
 M.sin(a[11])*M.cos(a[12]),M.sin(a[12]),M.cos(a[11])*M.cos(a[12]),a[14]]
},
card='SNOW GIVES THE LIGHT BACK,SEA ICE KEEPS SOME,OLD ICE KEEPS ALL BUT BLUE,BLACK ICE KEEPS MOST,THE SEA KEEPS IT ALL'.split(','),
fr=x=>{
 t=x;o=u;u=cam(x);k++;draw(4,4);draw(1,1);draw(2,2+(k&1));draw(3,6)
 // titles
 let j=M.min(4,x/24|0),l=x-j*24-(j?1:8)
 if(x<7)P.innerHTML='<b>ALBEDO</b><p>THE FRACTION OF LIGHT GIVEN BACK<p>CLAUDE OPUS 5.6'
 else if(l<0)P.style.opacity=0
 if(l>0)P.innerHTML='<p>'+card[j]
 P.style.opacity=+(x>1&&x<6||l>0&&l<5.5)
}
for(i=0;i<6;i++)alloc(i)
// the driver compiles while the score is written
g.flush()

// the score: 32 kHz stereo, a dry bus and a reverb bus
let au=new AudioBuffer({length:N*32e3,sampleRate:32e3,numberOfChannels:2})
{let S=32e3,T=N*S,L=au.getChannelData(0),R=au.getChannelData(1),A=new Float32Array(T),B=new Float32Array(T),r=M.random,i,j,k,s,
// six notes per chord, twenty chords of six seconds, offset 20
Q=':FMTVYCJMRVY?FORVYAHMRTY>FMRVY?FORVY<HORW[AHMQTYCJRVY]>JQTY]?FORV[<HOTW[CJRVY^?KRVY^<HRW[^AHQTY]?FORVY>FMRVY<HORW[:FMRVY',
f=m=>6.2832*440*2**((m-69)/12)/S,
// struck string (b=0) or glass (b=1)
Z=(t,m,v,b,p)=>{let w=f(m),s=t*S|0,n=M.min(S*7,T-s),k=0,e=v,q=1-(b?.5:.7)*(m/70)**2/S,y,d;for(;k<n;k++){e*=q;d=e*e/v;y=(b?M.sin(w*k)*e+.35*M.sin(w*2.76*k)*d+.15*M.sin(w*5.4*k)*d*e/v:M.sin(w*k)*e+.5*M.sin(w*2.003*k)*d+.25*M.sin(w*3.005*k)*d*e/v+.1*M.sin(w*4.01*k)*d*d/v)*M.min(1,k/(b?30:90));L[s+k]+=y*(1-p);R[s+k]+=y*p;A[s+k]+=y*(1.2-p);B[s+k]+=y*(.2+p)}}
for(j=0;j<20;j++){
 let c=j/4|0
 // bowed strings, each chord leaning into the next
 for(i=0;i<6;i++){
  let m=Q.charCodeAt(j*6+i)-20,w=f(m)/6.2832,a=j*6-1.5,b=a+10,v,o,e,g=(i?.1:.07)*[1,1.1,.8,1.3,.9][c],x=0,y=0,l=0,n=0,p=r(),q=r(),h=r(),z=r()*9
  for(k=M.max(0,a*S|0);k<M.min(T,b*S);k++){
   if(!(k&63)||!v){let t=k/S;e=M.max(0,M.min(1,(t-a)/4,(b-t)/4))**2*g;v=w*(1+.002*M.sin(t*5+z));o=.09+.03*c*(c<4)+.04*M.sin(t*.5+z)}
   p=(p+v*1.002)%1;q=(q+v*.998)%1;h=(h+v)%1
   x+=(p+h-1-x)*o;y+=(x-y)*o
   l+=(q+h-1-l)*o;n+=(l-n)*o
   L[k]+=y*e;R[k]+=n*e;A[k]+=y*e;B[k]+=n*e
  }
 }
 // the theme
 for(i=0;i<8;i++){
  let m='R Y  V  V TR    O R  W  V T     R Y  V  V TR    O R  W  V T   Q V  [  Y V   Q   R  W  V T   O   R Y  V  V TR    O R  W  V T   Q R Y  V  V TR    O R  W  V T  R  '.charCodeAt(j*8+i)
  if(m>32)Z(j*6+i*.75+r()*.03,m-8-(c==2)*12,(i?.075:.095)+.02*r()+(c==3)*.02,0,.4+.03*i)
 }
 // glass, sixteenths in the moving chapters
 if(c&1||j>16)for(i=0;i<16;i++)Z(j*6+i*.375+r()*.02,Q.charCodeAt(j*6+1+[0,2,4,3,1,4,2,3][i%8])-8+(i%5==4)*12,(.018+.014*M.sin(i*.4)**2)*(c>3?.7:1),1,r())
}
// one note opens each chapter. Its echoes fall off by the albedo
for(j=0;j<5;j++)for(i=0;i<14;i++){k=.17*[.85,.6,.4,.1,.06][j]**i;if(k>.004)Z(j*24+i*.75+.02,81-(j&1)*3,k,1,i&1?.8:.2)}
// wind, two gusting resonators; cracks that sing downwards through the lake ice
let a=0,b=0,c=0,d=0
for(i=0;i<T;i++){
 let t=i/S,g=[.05,.03,.012,.02,.012][t/24|0]*(.25+(.5+.5*M.sin(t*.4+2*M.sin(t*.17)))**2),e=.07+.045*M.sin(t*.33+3*M.sin(t*.07))
 a+=e*b;b+=e*(r()-.5-a-.35*b);c+=e*1.2*d;d+=e*(r()-.5-c-.35*d)
 L[i]+=b*g;R[i]+=d*g;A[i]+=b*g;B[i]+=d*g
}
for(j=0;j<11;j++){s=(j<3?26+j*7:71+j*2.1+r())*S|0;let o=r(),v=.05+.05*r(),h=.35+.4*r();for(k=0;k<S*1.6;k++){let t=k/S,y=M.sin(2200*M.sqrt(t+.0004)*h)*v*M.exp(-t*4)*M.min(1,t*200);L[s+k]+=y*(1-o)*.5;R[s+k]+=y*o*.5;A[s+k]+=y;B[s+k]+=y}}
// reverb: eight damped delays per side
for(j=0;j<2;j++){
 let I=j?B:A,O=j?R:L,E=[1557,1789,2111,2399,2833,3297,3821,4453].map(n=>[new Float32Array(n+j*37),0]),y=[]
 for(i=0;i<T;i++){
  s=0
  for(k=8;k--;)s+=y[k]=E[k][0][i%E[k][0].length]
  for(k=8;k--;)E[k][0][i%E[k][0].length]=I[i]*.16+(E[k][1]+=(y[k]-s/4-E[k][1])*.55)*.955
  O[i]+=(y[0]-y[1]+y[2]-y[3]+y[4]-y[5])*.9
 }
}
s=0
for(i=0;i<T;i++)s=M.max(s,M.abs(L[i]),M.abs(R[i]))
for(i=0;i<T;i++){k=M.min(1,(T-i)/S/6)/s;L[i]=M.tanh(L[i]*k)*.72;R[i]=M.tanh(R[i]*k)*.72}}

t=0;u=o=cam(0);draw(0,0);draw(5,5)
window.TT=T;window.fbo=f;window.cam=cam;window.SS=S;window.fr=fr;window.cv=C;window.gl=g;window.audio=au //DEV
if(window.CAP)return //DEV
let lv=[540,720,900,1080,1440,2160],n=lv.indexOf(+location.hash.slice(1)),s,title=e=>{
 n=M.max(0,M.min(5,n+(e?(e.key=='ArrowRight')-(e.key=='ArrowLeft'):0)))
 P.innerHTML='<b>ALBEDO</b><p>CLICK TO PLAY / &larr; '+lv[n]+'p &rarr;'
 P.style.opacity=1
}
// time a heavy frame and offer the resolution that this GPU can hold
if(n<0){
 for(i=5;i--;){s=performance.now();fr(26);g.readPixels(0,0,1,1,6408,5121,new Uint8Array(4));s=performance.now()-s}
 n=M.max(0,M.min(4,5-1.45*M.log2(s/9)))|0
 fr(0)
}
title()
onkeydown=e=>{if(P.onclick)title(e)}
P.onclick=async function play(){
 P.onclick=0
 C.height=H=lv[n];C.width=W=H*16/9
 for(i=1;i<4;i++)alloc(i)
 k=0;D.body.requestFullscreen().catch(()=>0);P.style.cursor='none'
 let due=FRAME_PACER(),ac=new AudioContext(),sc=ac.createBufferSource()
 sc.buffer=au;sc.connect(ac.destination)
 await ac.resume();sc.start();let s=performance.now()
 let loop=now=>{
  // the audio clock moves in steps, the display clock does not
  let x=(now-s)/1e3
  if(x<N){if(due(now))fr(x);requestAnimationFrame(loop)}
  else{ac.close();P.style.cursor='';P.onclick=play;title()}
 }
 requestAnimationFrame(loop)
}
})()
