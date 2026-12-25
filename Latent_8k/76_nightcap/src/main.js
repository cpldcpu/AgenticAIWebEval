(async()=>{
let D=document,M=Math,W=2560,H=1440,N=120,F=36160,X=3553,i,t,k=0,last=-9
if(window.CAPW){W=CAPW;H=CAPH} //DEV
D.body.innerHTML=`<style>*{margin:0}body{background:#000;color:#fff;font:1.5vw Georgia;letter-spacing:.4em;overflow:hidden}canvas,div{position:fixed;width:100%;height:100%;object-fit:contain}div{top:-9vh;display:grid;place-content:end center;text-align:center;transition:opacity 1.5s;text-shadow:0 0 2vw #000}b{font:200 6vw Georgia;letter-spacing:.2em}</style><canvas id=C width=${W} height=${H}></canvas><div id=P><b>NIGHTCAP</b><p>WAIT`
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
let V,alloc=i=>{
 g.activeTexture(33984+i);g.bindTexture(X,Y[i]=g.createTexture())
 g.texStorage2D(X,8,34842,i<3?2048:W,i<3?1024:H)
 g.texParameteri(X,10241,9987)
 g.texParameteri(X,10242,i<3?10497:33071),g.texParameteri(X,10243,33071)
},draw=(p,n,m)=>{
 let w=n<3?2048:W,h=n<3?1024:H
 g.useProgram(q[p]);g.bindFramebuffer(F,n<7?f:null)
 if(n<7)g.framebufferTexture2D(F,36064,X,Y[n],0)
 g.viewport(0,0,w,h)
 g.uniform4fv(g.getUniformLocation(q[p],'R'),[w,h,k,t,...V,m])
 // the texture that is written must not be bound for reading
 g.uniform1iv(g.getUniformLocation(q[p],'B'),[0,1,2,3,5-(k&1),4+(k&1),6].map(x=>x==n?n?0:1:x))
 g.drawArrays(4,0,3)
 g.activeTexture(33984+n);if(n<6&&n-3)g.generateMipmap(X)
}
// second, then turn, height angle, distance, zoom, height of the target
let S=[
[0,62,37,26,17,1.6],
[13,52,33,26,17,1.9],
[25,20,24,26,20,.9],
[33,-8,22,26,17,1.2],
[43,2,27,34,7.2,3.4],
[48,12,28,32,8.5,3.1],
[56,21,29,28,14,2.8],
[61,25,24,28,16,2.7],
[67,8,9,24,8,3.2],
[73,-10,-12,15.3,2,5.2],
[79,-6,-4,17,3,3.9],
[84,-2,4,17,3.8,3.2],
[89,4,9,17,4.8,2.5],
[95,6,-12,15.3,1.7,5.4],
[100,8,-17,15.3,1.3,6.7],
[105,11,-14,15.3,1.5,6.1],
[109,15,-2,18,3,4.4],
[113,20,22,24,11,2.4],
[118,4,8,25,7,5.4],
[120,2,8,25,7,5.6]],
// second, index of the glass, of the spirit, blur of the background.
// The glass sinks to the index of the spirit, then to that of air. The drink stands for a while, then goes too
G=[[0,1.51,1.36,.035],[74,1.51,1.36,.035],[79,1.36,1.36,.035],[81,1.36,1.36,.035],[86,1,1.36,.035],[89,1,1.36,.035],[93.5,1,1,.035],[95,1,1,.035],[98,1,1,0],[103,1,1,0],[105,1,1,.035],[107.5,1,1.36,.035],[110.5,1.51,1.36,.035]],
// straight lines between the keys, then averaged over a few seconds: no corners
key=(S,x,w)=>S[0].slice(1).map((_,c)=>{
 let s=0,i,j,u
 for(j=0;j<32;j++){u=M.max(0,x+(j/15.5-1)*w);for(i=1;i<S.length-1&&S[i][0]<u;)i++;let a=S[i-1],b=S[i];s+=a[c+1]+(b[c+1]-a[c+1])*M.min(1,(u-a[0])/(b[0]-a[0]))}
 return s/32
}),
cam=x=>{
 let [a,e,d,z,y]=key(S,x,2.5),[n,l,b]=key(G,x,1)
 a/=57.3;e/=57.3;let s=M.sin(a),c=M.cos(a),p=M.sin(e),r=M.cos(e)
 return [s*r*d,y+p*d,c*r*d,z,c,0,-s,0,-s*p,r,-c*p,0,-s*r,-p,-c*r,0,n,l,b]
},
fr=x=>{
 t=x;V=cam(x);k++
 if(window.VV)V=VV(x,V) //DEV
 let b=V[18],j=M.abs(x-last)>.1,l=M.min(x,120-x)<11
 // while lights change, the two pictures of the room take turns
 if(j||l&&k&1)draw(0,0,0)
 V[18]=M.max(b,.005)
 if(j||l&&!(k&1))draw(0,1,1)
 if(j||l||x>94&&x<109)draw(1,2,0)
 last=x
 if(b<.006)draw(0,6,3)
 draw(2,3,b<.006?3:0);draw(3,4+(k&1),0);draw(4,7,0)
 P.innerHTML=x<20?'<b>NIGHTCAP</b><p>CLAUDE OPUS 5.6':'<p style="position:absolute;left:63%;bottom:0;font-size:2.5vw;text-align:left">GLASS '+V[16].toFixed(2)+'<br>SPIRIT '+V[17].toFixed(2)
 P.style.opacity=+(x>3&&x<9||x>72&&x<95)
}
for(i=0;i<7;i++)alloc(i)
// the driver compiles while the score is written
g.flush()

window.TT=N;window.cam=cam;window.SS=S;window.fr=fr;window.cv=C;window.gl=g //DEV
if(window.CAP&&!window.AUD)return //DEV

// the score: 72 bpm, 36 bars, A major. 32 kHz stereo, a dry bus and a reverb bus
let au=new AudioBuffer({length:N*32e3,sampleRate:32e3,numberOfChannels:2})
{let S=32e3,T=N*S,L=au.getChannelData(0),R=au.getChannelData(1),A=new Float32Array(T),B=new Float32Array(T),r=M.random,j,s,
f=m=>6.2832*440*2**((m-69)/12)/S,
// five notes that agree with each other: every voice may turn them over
deg=n=>[69,71,73,76,78][(n%5+5)%5]+12*M.floor(n/5),
out=(i,y,p,w)=>{L[i]+=y*(1-p);R[i]+=y*p;A[i]+=y*w*(1.1-p);B[i]+=y*w*(.1+p)},
// a struck glass: its overtones are not whole multiples
bell=(t,m,v,p)=>{
 // without the glass the overtones are pure
 let z=+(t<80||t>107),w=f(m),s=t*S|0,k,e
 for(k=0;k<S*4&&s+k<T;k++)e=k/S*(1+m/90),out(s+k,v*M.min(1,k/60)*(M.sin(w*k)*M.exp(-e*1.1)+M.sin(w*(2+.32*z)*k)*M.exp(-e*4)*.35+M.sin(w*(4+.25*z)*k)*M.exp(-e*9)*.2+M.sin(w*(6+.6*z)*k)*M.exp(-e*22)*.12),p,1)
},
low=(t,f0,f1,v,d)=>{for(let x=0;x<S*.6;x++)s=(t*S|0)+x,j=x/S,s<T&&out(s,M.sin(6.2832*(f1*j+(f0-f1)*(1-M.exp(-j*30))/30))*M.exp(-j*d)*v,.5,.15)},
bar=10/3,b,i,x
// the lights
for(i=0;i<14;i++)bell(1.67+i*bar/4,deg([5,2,4,1,0,-3,-5,2,4,7,5,9,7,4][i]),.09+.02*(i>3&&i<8),i%2*.5+.25)
for(b=4;b<33;b++){
 let t=b*bar,c=b%8+(b>15&&b<24||b>27)*8,beat=b>13&&b<20||b>27&&b<32,full=b>27&&b<32
 // the tune, its mirror image and a higher copy. The copies come closer until all three are one
 let late=b<22?4:[4,3,2,2,1,1,0,0,0,0,0][b-22]
 for(i=0;i<8;i++){
  let n=parseInt('6..4..3.4...2...3..4..6.7...6...9..7..6.7...4...6..4..3.2.......7.6.4.6.8...7.6.5.4.3.5.6......46.8.9.8.b...9.7.8.7.6.5.8.......'[c*8+i],16)-2,e=bar/8
  if(n>=-2&&b<32){
   bell(t+i*e,deg(n),.13,.4+.2*r())
   if(b>9)bell(t+(i+late)*e,deg(late?3-n:n),.085,.12)
   if(b>13)bell(t+(i+late*2)*e,deg(n+5),.05,.88)
  }
 }
 // bowed glass: slow sines that beat against each other
 for(let [i,m] of [[54,61,64,69],[50,57,66,69],[57,61,64,73],[52,59,64,71],[54,61,64,69],[50,57,66,73],[47,59,62,69],[52,59,64,69],[50,57,61,66],[52,59,64,66],[49,56,61,64],[54,57,61,64],[47,59,62,66],[50,57,62,66],[52,59,64,69],[52,59,64,68]][c].entries()){
  if(full)for(x=0;x<4;x++)bell(t+(x*4+i*3%4)*bar/16,m+24,.035,i%2*.8+.1)
  let w=f(m),v=(b<10?.028:.036)*(full?1.5:1)*(b>31?.6:1),p=.2+.2*i
  for(x=0;x<S*5&&(s=t*S+x|0)<T;x++){let u=x/S;out(s,(M.sin(w*x)+M.sin(w*1.003*x+1)+(full?.5:.22)*M.sin(w*2*x)+(full?.3:.08)*M.sin(w*3.001*x))*v*M.min(1,u/1.2,(5-u)/1.8),p,.5)}
 }
 // bass
 if(b>9&&b<32)for(let [i,l] of beat?[[0,.9],[3,.35],[4,.9],[7,.35]]:[[0,2.6]]){
  let w=f([42,38,45,40,42,38,35,40,38,40,37,42,35,38,40,40][c]+(i==7?7:0))
  for(x=0;x<S*l&&(s=(t+i*bar/8)*S+x|0)<T;x++){let y=M.sin(w*x+.8*M.sin(w*x)*M.exp(-x/S*3))*M.min(1,x/200,(l*S-x)/1500)*(beat?.2:.13);L[s]+=y;R[s]+=y}
 }
 // the knock on the table, brushes and ticks
 if(b>13&&b<22||b==26)low(t,190,62,.5,9)
 if(beat){
  low(t,150,48,.42,8);low(t+bar*.4375,140,48,.25,10)
  for(i=0;i<16;i++){
   let z=0,y,h=i%8==4,q=(t+i*bar/16+(i%2)*.03)*S|0
   for(x=0;x<S*(h?.25:.05);x++)y=r()-.5,out(q+x,(y-z*(h?.4:1))*M.exp(-x/S*(h?17:i%4==2?50:110))*(h?.22:i%2?.05:.09),.35+.3*(i%2),.35),z=y
  }
 }
}
// reverb: eight damped delays per side
for(j=0;j<2;j++){
 let I=j?B:A,O=j?R:L,Q=[1557,1789,2111,2399,2833,3297,3821,4453].map(n=>[new Float32Array(n+j*37),0]),y=[],i,k
 for(i=0;i<T;i++){
  s=0
  for(k=8;k--;)s+=y[k]=Q[k][0][i%Q[k][0].length]
  for(k=8;k--;)Q[k][0][i%Q[k][0].length]=I[i]*.14+(Q[k][1]+=(y[k]-s/4-Q[k][1])*.6)*.95
  O[i]+=(y[0]-y[1]+y[2]-y[3]+y[4]-y[5])*.8
 }
 // the end is the beginning, backwards
 for(i=0;i<bar*4*S;i++)s=M.min(1,(bar*4-i/S)/3),O[T-1-i]=O[T-1-i]*(1-s)+O[i]*s*1.2
 for(i=0;i<T;i++)O[i]=M.tanh(O[i]*1.5)*.9
}
}
window.audio=au //DEV
if(window.CAP)return //DEV
// time a heavy frame and take the resolution that this GPU can hold
let n=+location.hash.slice(1),play=async()=>{
 P.onclick=0
 C.height=H=n;C.width=W=H*16/9
 for(i=3;i<7;i++)alloc(i)
 k=0;last=-9;D.body.requestFullscreen().catch(()=>0);P.style.cursor='none'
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
},title=()=>{P.innerHTML='<b>NIGHTCAP</b><p>CLICK TO PLAY '+n+'p';P.style.opacity=1;P.onclick=play}
if(!n){
 for(i=5;i--;){n=performance.now();fr(20);g.readPixels(0,0,1,1,6408,5121,new Uint8Array(4));n=performance.now()-n}
 n=n<9?1440:n<18?1080:n<35?720:540
 fr(0)
}
title()
})()
