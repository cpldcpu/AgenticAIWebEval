(async()=>{
let D=document,M=Math,W=2560,H=1440,N=120,F=36160,X=3553,i,t,k=0
if(window.CAPW){W=CAPW;H=CAPH} //DEV
D.body.innerHTML=`<style>*{margin:0}body{background:#000;color:#fff;font:1.5vw Georgia;letter-spacing:.4em;overflow:hidden}canvas,div{position:fixed;width:100%;height:100%;object-fit:contain}div{top:-9vh;display:grid;place-content:end center;text-align:center;transition:opacity 1.5s;text-shadow:0 0 2vw #000}b{font:200 6vw Georgia;letter-spacing:.2em}</style><canvas id=C width=${W} height=${H}></canvas><div id=P><b>STRING QUARTER</b><p>WAIT`
await new Promise(r=>setTimeout(r,50))
let g=C.getContext('webgl2'),q=[],Y=[],f=g.createFramebuffer()
g.getExtension('EXT_color_buffer_float')
g.getExtension('OES_texture_float_linear')
g.bindFramebuffer(F,f)
for(i=0;i<5;i++){
 let p=q[i]=g.createProgram()
 ;['void main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}','#define PASS '+i+'\n'+SCENE_SRC].map((c,k)=>{
  let h=g.createShader(35633-k);g.shaderSource(h,'#version 300 es\n'+c);g.compileShader(h);g.attachShader(p,h)
  if(!g.getShaderParameter(h,35713))console.error(i,g.getShaderInfoLog(h)) //DEV
 })
 g.linkProgram(p)
}
// texture 0 new samples, 1 and 2 history, 3 noise, 4 the score, 5 the picture with its lights
let u,o,wide=(n,W)=>n-3?W:1024,alloc=i=>{
 g.activeTexture(33984+i);g.bindTexture(X,Y[i]=g.createTexture())
 g.texStorage2D(X,i-3?8:1,34842,wide(i,W),wide(i,H))
 g.texParameteri(X,10241,i-3?9987:9729)
 if(i-3)g.texParameteri(X,10242,33071),g.texParameteri(X,10243,33071)
},draw=(p,n)=>{
 let w=wide(n,W),h=wide(n,H)
 g.useProgram(q[p]);g.bindFramebuffer(F,n<6?f:null)
 if(n<6)g.framebufferTexture2D(F,36064,X,Y[n],0)
 g.viewport(0,0,w,h)
 g.uniform4fv(g.getUniformLocation(q[p],'R'),[t,w,h,k,...u,...o])
 // unit order seen by the shader: samples, old history, new history, noise, score
 g.uniform1iv(g.getUniformLocation(q[p],'B'),[0,k&1?1:2,k&1?2:1,3,4,5].map(x=>x==n?4:x))
 g.drawArrays(4,0,3)
 g.activeTexture(33984+n);if(n<6&&n-3)g.generateMipmap(X)
}
// sideways, height, along, yaw, pitch | change of these per second | zoom | courier along, sideways, speed | car along, speed
let S=[
[-1,.8,31,.1,-.62, 0,.02,.4,0,.03, 1.4, 0,2,0, 0,0],
[0,1.6,42,.1,.75, .1,0,.7,.01,-.05, 1.2, 0,2,0, 0,0],
[-3,1.6,100,-.02,.05, .05,0,.4,0,0, 1.3, 112,1.6,5, 0,0],
[4.6,.4,41,-.1,.05, 0,.02,.5,0,0, 1.5, 54,2,1, 190,-7],
[-4.8,1.1,71,1.35,-.0, .05,0,5.5,-.09,.005, 1.2, 71.5,3.6,5.6, 0,0],
[4,1.8,78,-.8,.2, 0,.03,.6,.02,0, 1.1, 0,2.5,0, 0,0],
[1.5,.7,92,.0,.06, .05,0,.3,-.03,0, 1.4, 60,2,0, 185,-5],
[0,14,64,.2,-1.3, 0,.1,5,-.03,0, 1.1, 66,1.5,5, 0,0],
[1,1.4,128,.08,.0, .1,0,.6,-.01,0, 1.6, 141,2,4, 0,0],
[2,1.2,166,-.35,.14, .3,.1,1,-.01,0, 1.1, 180,3,2, 0,0],
[-1,2,184,-.45,.2, .5,.8,.3,-.05,-.01, 1.1, 201,1.5,2, 0,0],
[.5,1.5,158,-.17,.06, 0,.1,.7,0,0, 1.3, 172,2.2,2.8, 0,0]]
let cv=z=>8*M.sin(z*.019)+2*M.sin(z*.047),cam=x=>{
 let j=M.min(11,x/10|0),a=S[j],l=x-j*10,c=i=>a[i]+a[i+5]*l,y=c(3),p=c(4),z=c(2)
 return [cv(z)+c(0),c(1),z,j,M.cos(y),0,-M.sin(y),a[10],-M.sin(y)*M.sin(p),M.cos(p),-M.cos(y)*M.sin(p),0,
 M.sin(y)*M.cos(p),M.sin(p),M.cos(y)*M.cos(p),0,a[11]+a[13]*(j>10?M.min(l,6):l),a[12],a[14]+a[15]*l,0]
},
fr=x=>{t=x;o=u;u=cam(x);k++;draw(0,0);draw(1,1+(k&1));draw(4,5);draw(2,6)
 P.innerHTML=x<9?'<b>STRING QUARTER</b><p>EVERY LIGHT IS A NOTE<p>CLAUDE OPUS 5.6':'MERRY CHRISTMAS'
 P.style.opacity=+(x>1&&x<7||x>115&&x<119)
}
for(i=0;i<6;i++)i-4&&alloc(i)
// the driver compiles while the score is written
g.flush()

// the score: 96 bpm, 48 bars, E flat major over a falling bass. 32 kHz stereo, a dry bus and a reverb bus
let au=new AudioBuffer({length:N*32e3,sampleRate:32e3,numberOfChannels:2}),E=new Float32Array(16*3600)
{let S=32e3,T=N*S,L=au.getChannelData(0),R=au.getChannelData(1),A=new Float32Array(T),B=new Float32Array(T),r=M.random,j,s,
f=m=>6.2832*440*2**((m-69)/12)/S,
// step n of the scale
deg=n=>63+[0,2,4,5,7,9,11][n%7]+12*(n/7|0),
out=(i,y,p,w)=>{L[i]+=y*(1-p);R[i]+=y*p;A[i]+=y*w*(1.1-p);B[i]+=y*w*(.1+p)},
// a celesta note, which is also light
bell=(t,n,v,p,m=deg(n))=>{
 let w=f(m),s=t*S|0,k,e=v
 for(k=0;k<S*3&&s+k<T;k++){e*=1-m*m/1e8;out(s+k,(M.sin(w*k)*e+M.sin(w*4*k)*e*e/v*.25*(m<90)+M.sin(w*9.2*k)*e*M.exp(-k/500)*.12)*M.min(1,k/40),p,1)}
 for(k=0;n<16&&k<99&&(s=(t*30|0)+k)<3600;k++)E[s*16+n]+=v*9*M.exp(-k/18)
}
for(j=0;j<48;j++){
 let c=[0,4,5,2,3,0,1,4][j%8],t=j*2.5,x,y,z,w,a,v,i,
 beat=j>15&&j<32||j>35&&j<44,full=j>23&&j<32||j>35&&j<44
 // the tune
 for(i=0;i<8;i++){
  v=parseInt('b..9..b.8...6.8.9..7..9.6...4...7..a..c.b..9..7.8..a..c.b...8...'[j%8*8+i],16)
  if(v>=0)bell(t+i*.3125,v,.11,.35+.3*r()),full&&bell(t+i*.3125,16,.035,.7,deg(v)+12)
 }
 // broken chords run up and down the strings
 if(j>3&&j<46)for(i=0;i<16;i++)if(beat||!(i%2))bell(t+i*.15625,c+[0,4,7,2,9,4,7,6][(i+j)%8],(beat?.045:.03)*(i%4?.7:1),r())
 // bowed pad: three notes, two saws each, a filter that opens with the arc of the piece
 if(j>3)for(let n of [0,2,4,6]){
  w=f(deg(c+n)-(n?0:12))/6.2832;x=y=z=a=0;let p=r(),q=r(),l=0,h=0,o=full?.2:beat?.13:.07
  for(i=0;i<S*3.3&&(s=t*S+i|0)<T;i++){
   v=M.min(1,i/S/.8,3.3-i/S)*(beat?.6+.5*M.min(1,(i/S%.625)*3):.7)*(full?.065:.05)
   p=(p+w*1.003)%1;q=(q+w*.997)%1
   x+=(p-.5-x)*o;y+=(x-y)*o;l+=(q-.5-l)*o;h+=(l-h)*o
   L[s]+=y*v;R[s]+=h*v;A[s]+=y*v;B[s]+=h*v
  }
 }
 // bass
 if(j>7)for(i=0;i<(beat?8:1);i++){
  w=f(deg(c)-(c>3?36:24));a=beat?.3:2.4
  if(!beat||'10110110'[i]>0)for(x=0;x<a*S&&(s=(t+i*.3125)*S+x|0)<T;x++)y=M.sin(w*x+.6*M.sin(w*x)),v=M.min(1,x/300,(a*S-x)/900)*(beat?.18*M.min(1,.3+i%2):.07),L[s]+=y*v,R[s]+=y*v
 }
 // drums
 if(beat||j>11&&j<16)for(i=0;i<16;i++){
  s=(t+i*.15625+(i%2)*.02)*S|0;y=0
  if(beat?i==0||i==7&&j%2||i==10:i==0)for(x=0;x<S*.35;x++)v=M.sin(50*M.log(1+x/S*60)*.2*6+x/S*244)*M.exp(-x/S*11)*.5,L[s+x]+=v,R[s+x]+=v
  if(beat){
   if(i%8==4)for(x=0;x<S*.3;x++)v=r()-.5,y+=(v-y)*.5,out(s+x,(y*M.exp(-x/S*16)*.5+M.sin(x*.0306)*M.exp(-x/S*30)*.12),.5,.6)
   z=0;for(x=0;x<S*.06;x++)v=r()-.5,out(s+x,(v-z)*M.exp(-x/S*(i%4==2?50:110))*(i%2?.09:.16),.3+.4*(i%2),.2),z=v
  }
 }
}
// the courier rings twice
for(let t of [20.6,20.8,90.6,90.8])bell(t,16,.05,.8,101),bell(t,16,.04,.8,106.3)
// drizzle and the far city
let a=0,b=0
for(j=0;j<T;j++){a+=(r()-.5-a)*.02;b+=(r()-.5-b)*.02;s=M.min(1,j/S/4,(T-j)/S/4);L[j]+=(a*.16+(r()-.5)*.003)*s;R[j]+=(b*.16+(r()-.5)*.003)*s}
// reverb: eight damped delays per side
for(j=0;j<2;j++){
 let I=j?B:A,O=j?R:L,Q=[1557,1789,2111,2399,2833,3297,3821,4453].map(n=>[new Float32Array(n+j*37),0]),y=[],i,k
 for(i=0;i<T;i++){
  s=0
  for(k=8;k--;)s+=y[k]=Q[k][0][i%Q[k][0].length]
  for(k=8;k--;)Q[k][0][i%Q[k][0].length]=I[i]*.14+(Q[k][1]+=(y[k]-s/4-Q[k][1])*.6)*.94
  O[i]+=(y[0]-y[1]+y[2]-y[3]+y[4]-y[5])*.8
 }
}
for(j=0;j<T;j++)s=M.min(1,(T-j)/S/3)*1.6,L[j]=M.tanh(L[j]*s)*.9,R[j]=M.tanh(R[j]*s)*.9
}
g.activeTexture(33988);g.bindTexture(X,g.createTexture())
g.texImage2D(X,0,33326,16,3600,0,6403,5126,E)
g.texParameteri(X,10241,9729)
t=0;u=o=cam(0);draw(3,3)
window.TT=N;window.cam=cam;window.SS=S;window.fr=fr;window.cv=C;window.gl=g;window.audio=au //DEV
if(window.CAP)return //DEV
// time a heavy frame and take the resolution that this GPU can hold
let n=+location.hash.slice(1),play=async()=>{
 P.onclick=0
 C.height=H=n;C.width=W=H*16/9
 for(i of [0,1,2,5])alloc(i)
 k=0;D.body.requestFullscreen().catch(()=>0);P.style.cursor='none'
 let due=FRAME_PACER(),ac=new AudioContext(),sc=ac.createBufferSource()
 sc.buffer=au;sc.connect(ac.destination)
 await ac.resume();sc.start();let s=performance.now()
 let loop=now=>{
  // the audio clock moves in steps, the display clock does not
  let x=(now-s)/1e3
  if(x<N){if(due(now))fr(x);requestAnimationFrame(loop)}
  else{ac.close();P.style.cursor='';title()}
 }
 requestAnimationFrame(loop)
},title=()=>{P.innerHTML='<b>STRING QUARTER</b><p>CLICK TO PLAY '+n+'p';P.style.opacity=1;P.onclick=play}
if(!n){
 for(i=5;i--;){n=performance.now();fr(35);g.readPixels(0,0,1,1,6408,5121,new Uint8Array(4));n=performance.now()-n}
 n=n<12?1440:n<25?1080:n<45?720:540
 fr(0)
}
title()
})()
