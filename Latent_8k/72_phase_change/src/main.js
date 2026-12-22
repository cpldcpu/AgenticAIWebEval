(async()=>{
let D=document,M=Math,W,H,q=0,F=36160,X=3553,Z=35866,N=262144,BPS=128/60,BEATS=216,LEN=BEATS/BPS,i,j,k
D.body.innerHTML=`<style>body{margin:0;background:#000}canvas,div{position:fixed;width:100%;height:100%;object-fit:contain}div{display:grid;place-content:center;color:#fff;background:#0008;text-align:center;font:5vw system-ui;cursor:pointer}</style><canvas id=C></canvas><div id=P0>PHASE CHANGE<br>LOADING`
await new Promise(r=>setTimeout(r,50))
let g=C.getContext('webgl2')
for(let e of ['EXT_color_buffer_float','OES_texture_float_linear'])g.getExtension(e)
let prog=(src,pass)=>{
 let p=g.createProgram()
 for(let t of [35633,35632]){
  let s=g.createShader(t)
  g.shaderSource(s,`#version 300 es
precision highp float;precision highp int;
#define PASS ${pass}
${t==35633?'#define VS\n':''}`+src)
  g.compileShader(s);g.attachShader(p,s)
  if(!g.getShaderParameter(s,35713))console.error(pass,g.getShaderInfoLog(s)) //DEV
 }
 g.linkProgram(p)
 if(!g.getProgramParameter(p,35714))console.error(pass,g.getProgramInfoLog(p)) //DEV
 return p
}
// every texture stays bound to its own unit
let unit=0,tex=(w,h,format,filter=9728,target=X,depth)=>{
 let t=g.createTexture()
 g.activeTexture(33984+unit++);g.bindTexture(target,t)
 depth?g.texStorage3D(target,1,format,w,h,depth):g.texStorage2D(target,filter==9987?9:1,format,w,h)
 g.texParameteri(target,10241,filter)
 return t
},
fbo=(t,layers)=>{
 let f=g.createFramebuffer(),a=[]
 g.bindFramebuffer(F,f)
 for(let n=0;n<(layers||1);n++){a.push(36064+n);layers?g.framebufferTextureLayer(F,36064+n,t,0,n):g.framebufferTexture2D(F,36064,X,t,0)}
 g.drawBuffers(a)
 return f
}

// soundtrack: a shader, 2048 samples per row, dry and echo-send pairs
let TW=2048,TH=256,samples=M.ceil(LEN*48000),
audio=new AudioBuffer({length:samples,sampleRate:48000,numberOfChannels:2}),
mp=prog(MUSIC_SRC,1),mt=tex(TW,TH,34836),mf=fbo(mt),px=new Float32Array(TW*TH*4),
L=audio.getChannelData(0),Rr=audio.getChannelData(1),send=[new Float32Array(samples),new Float32Array(samples)]
g.useProgram(mp);g.viewport(0,0,TW,TH)
for(i=0;i<samples;i+=TW*TH){
 g.uniform4f(g.getUniformLocation(mp,'R'),i,0,0,0)
 g.drawArrays(4,0,3);g.readPixels(0,0,TW,TH,6408,5126,px)
 for(j=0;j<TW*TH&&i+j<samples;j++){
  L[i+j]=px[j*4];Rr[i+j]=px[j*4+1];send[0][i+j]=px[j*4+2];send[1][i+j]=px[j*4+3]
 }
}
// cross-feeding dotted-eighth echo plus short room taps
for(i=0;i<samples;i++)for(k=0;k<2;k++){
 let c=k?Rr:L
 send[k][i]+=.45*(send[1-k][i-16875]||0)
 c[i]=M.tanh(c[i]+.55*(send[1-k][i-16875]||0)+.25*(send[k][i-1933-k*311]||0))
}

let S=i=>prog(SCENE_SRC,i),p2g=S(0),grid=S(1),g2p=S(2),dots=S(3),blur=S(4),post=POST_SRC,shade=prog(post,0),lens=prog(post,1)
// units: 0 state, 1 grid sum, 2 grid velocity, 3 home and words, 4/5 depth, 6 thickness, 7 HDR, 8 lettering
unit=0
let state=tex(512,512,34836,9728,Z,8),gsum=tex(1024,384,34836,9729),gvel=tex(1024,384,34836),
shapes=tex(512,1024,34836)
unit=8
let text=tex(2048,1024,32856,9987),d0,d1,th,hdr,f0,f1,ft,fh
let state2=tex(512,512,34836,9728,Z,8),states=[state,state2],sf=[fbo(state,8),fbo(state2,8)],
fsum=fbo(gsum),fvel=fbo(gvel),
// quality level q = 0, 1, 2: all, half or a quarter of the particles, at 1080p, 900p or 720p
targets=()=>{
 H=1080-180*q;W=H*16/9
 if(window.CAPW){W=CAPW;H=CAPH} //DEV
 C.width=W;C.height=H;unit=4
 d0=tex(W,H,34836);d1=tex(W,H,34836);th=tex(W/2,H/2,34842,9729);hdr=tex(W,H,34842,9987);g.texParameteri(X,10242,33071);g.texParameteri(X,10243,33071)
 f0=fbo(d0);f1=fbo(d1);ft=fbo(th);fh=fbo(hdr)
 let rb=g.createRenderbuffer()
 g.bindFramebuffer(F,f0);g.bindRenderbuffer(36161,rb);g.renderbufferStorage(36161,33190,W,H);g.framebufferRenderbuffer(F,36096,36161,rb)
}

// the particles start as the letters LATENT; two more word shapes wait for them later
let c2=D.createElement('canvas'),x=c2.getContext('2d'),
home=new Float32Array(N*8),
rnd=n=>(n=M.sin(n*12.9898)*43758.5453)-M.floor(n)
c2.width=256;c2.height=64
x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle'
;['LATENT','THANK YOU'].map((word,w)=>{
 x.clearRect(0,0,256,64);x.font='900 62px Arial Black,Arial'
 w?x.fillText(word,128,34,250):[...word].map((c,n)=>x.fillText(c,21+n*42.7,34,36))
 let d=x.getImageData(0,0,256,64).data,lit=[]
 for(i=0;i<16384;i++)if(d[i*4+3]>127)lit.push(i)
 for(i=0;i<N;i++){
  let n=lit[M.floor(i*.618034%1*lit.length)],px=(n%256+rnd(i)),py=(n/256|0)+rnd(i+.3),
  X_=8+px*.4375,o=(w*N+i)*4
  home[o]=X_
  home[o+1]=w?32+(34-py)*.44:18+(56-py)*.5
  home[o+2]=24+(rnd(i+.7)-.5)*(w?4:13)
  home[o+3]=4*(n%256*6>>8)+3
 }
})
g.activeTexture(33987);g.texSubImage2D(X,0,0,0,512,1024,6408,5126,home)

let cv2=D.createElement('canvas'),t2=cv2.getContext('2d')
cv2.width=2048;cv2.height=1024
t2.fillStyle='#000';t2.fillRect(0,0,2048,1024)
t2.fillStyle='#fff';t2.textAlign='center';t2.textBaseline='middle';t2.letterSpacing='14px'
;['PHASE CHANGE','LATENT · CLAUDE SONNET 5.6 · CLAUDE CODE'].map((s,n)=>{
 t2.font='300 '+(n?52:112)+'px Segoe UI,system-ui'
 t2.fillText(s,1024,n*128+66,2000)
})
g.activeTexture(33992);g.texSubImage2D(X,0,0,0,6408,5121,cv2);g.generateMipmap(X)

let sim=0,cur=0,
reset=()=>{
 let a=new Float32Array(N*8*4)
 for(i=0;i<N;i++){
  a.set(home.subarray(i*4,i*4+3),i*4);a[i*4+3]=1
  a[(5*N+i)*4]=a[(6*N+i)*4+1]=a[(7*N+i)*4+2]=1
 }
 sim=cur=0
 g.activeTexture(33984);g.bindTexture(Z,state)
 g.texSubImage3D(Z,0,0,0,0,512,512,8,6408,5126,a)
},
ss=(a,b,v)=>{v=M.min(1,M.max(0,(v-a)/(b-a)));return v*v*(3-2*v)},
// phase: 0 solid, 1 liquid, 2 gas, 3 plasma, 4 crystal (the final beats melt it again)
phaseAt=b=>b<32?0:b<96?1:b<128?2:b<176?3:b<204?4:1,
// camera shots: first beat, azimuth %, elevation %, distance, target height, turn per mille
shots=[0,0,12,122,24,0,16,40,16,92,12,-16,32,20,20,80,12,8,48,8,34,90,9,10,64,-60,52,84,9,24,80,-125,18,84,10,12,96,55,4,96,26,-12,112,-50,-6,90,32,18,128,0,10,82,30,14,136,75,35,76,28,-20,152,0,5,118,30,0,176,-45,22,128,22,14,204,-20,22,96,14,8],
uni=(p,R,units)=>{
 g.useProgram(p)
 g.uniform4fv(g.getUniformLocation(p,'R'),R)
 units&&g.uniform1iv(g.getUniformLocation(p,'B'),units)
},
draw=(f,w,h,n=3,mode=4)=>{g.bindFramebuffer(F,f);g.viewport(0,0,w,h);g.drawArrays(mode,0,n)},
uniforms=b=>{
 let ph=phaseAt(b),t=b-[0,32,96,128,176][ph],s=0
 while(shots[s+6]<=b)s+=6
 let [b0,az,el,dist,ty,turn]=shots.slice(s,s+6),d=b-b0,f=b%1,
 drums=b<8||b>=28&&b<32||b>=92&&b<128||b>=176&&b<192||b>=212?0:1,
 kick=drums*M.exp(-f*7)
 az=az/100+turn*d/1000;el/=100;dist-=d*.35+2.5*kick*(ph==1||ph==3)
 let ta=[64,ty,24],ro=[64+dist*M.sin(az)*M.cos(el),ty+dist*M.sin(el),24+dist*M.cos(az)*M.cos(el)],
  // chrome ball: drops into the pool, then stirs it
 ba=(b-48)*.36,
 ball=[64+34*M.sin(ba),9+M.max(0,48-b)*40,24+13*M.cos(ba),b>47&&b<80?9:0],
piston=b>=80&&b<92?13*(1-M.cos((b-80)*M.PI/2)):0
 return [b,ph,t,kick*[.8,1,0,1,.3][ph],...ro,1<<q,...ta,0,...ball,W,H,ph<2?.0013:0,piston]
},
step=()=>{
 let R=uniforms(sim/360*BPS)
 // free particles only need the grid for the shadows: once a frame
 if(R[1]<3||!(sim%6)){
  uni(p2g,R)
  g.bindFramebuffer(F,fsum);g.clear(16384);g.enable(3042);g.blendFunc(1,1)
  draw(fsum,1024,384,27*N>>q,0);g.disable(3042)
  uni(grid,R,[1,1]);draw(fvel,1024,384)
 }
 uni(g2p,R,[2,3]);draw(sf[cur^1],512,512>>q)
 cur^=1
 g.activeTexture(33984);g.bindTexture(Z,states[cur])
 sim++
},
render=time=>{
 let b=time*BPS,R=uniforms(b),ph=R[1]
 // sphere impostors: depth, speed and letter
 uni(dots,R,[3,3]);g.enable(2929);g.bindFramebuffer(F,f0);g.clear(16640);ph==3||draw(f0,W,H,N>>q,0);g.disable(2929)
 // thickness, additive at half size
 R[11]=1;uni(dots,R,[3,3]);g.bindFramebuffer(F,ft);g.clear(16384);g.enable(3042);g.blendFunc(1,1);draw(ft,W/2,H/2,N>>q,0);g.disable(3042)
 let passes=[2,3,1,0,2][ph]
 for(i=0;i<passes;i++){R[11]=0;uni(blur,R,[4,4]);draw(f1,W,H);R[11]=1;uni(blur,R,[5,5]);draw(f0,W,H)}
 uni(shade,R,[4,6,1]);draw(fh,W,H)
 g.activeTexture(33991);g.generateMipmap(X)
 // lettering: title and credits
 let title=b>=200?ss(208,210,b):ss(0,1,b)*(1-ss(5,7,b))
 R.splice(12,4,0,title,1,ss(209,211,b))

 uni(lens,R,[7,8])
 draw(null,W,H)
}
let fr=time=>{ //DEV
 let to=M.floor(time*60+1e-6)*6 //DEV
 if(to<sim)reset() //DEV
 while(sim<to){step();sim%360||g.finish()} //DEV
 render(time) //DEV
} //DEV
q=+(window.Q||0) //DEV
targets();reset()
window.audio=audio;window.fr=fr;window.cv=C;window.gl=g;window.info=()=>sim //DEV
window.dbg=()=>{let a=new Float32Array(N*4),o=[];for(let l of [0,1]){g.bindFramebuffer(F,sf[cur]);g.readBuffer(36064+l);g.readPixels(0,0,512,512,6408,5126,a);let lo=[1e9,1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9,-1e9],m=[0,0,0,0],bad=0;for(let i=0;i<N*4;i++){let v=a[i],k=i%4;if(!(v==v)){bad++;continue}lo[k]=M.min(lo[k],v);hi[k]=M.max(hi[k],v);m[k]+=v/N}o.push([lo,m,hi,bad].map(x=>x.length?x.map(n=>+n.toFixed(3)):x))}return JSON.stringify(o)} //DEV
if(window.CAP){P0.remove();return} //DEV
// time a few real frames, take the fastest and pick a quality level from it
let cost=1e9
for(k=5;k--;){
 let t0=performance.now()
 for(j=6;j--;)step()
 render(0);g.readPixels(0,0,1,1,6408,5121,new Uint8Array(4))
 cost=M.min(cost,performance.now()-t0)
}
q=M.min(2,cost/15|0);P0.innerText='PHASE CHANGE\nCLICK'
P0.onclick=async()=>{
 let due=FRAME_PACER(),ac=new AudioContext(),sc=ac.createBufferSource(),panel=P0
 sc.buffer=audio;sc.connect(ac.destination)
 D.body.requestFullscreen().catch(()=>0);panel.remove()
 await ac.resume()
 targets();reset()
 let start=ac.currentTime;sc.start()
 let loop=now=>{
  let time=ac.currentTime-start,end=time>=LEN
  if(due(now)||end){
   // follow the song; after a stall catch up a few frames at a time
   let to=M.min(M.floor(M.min(time,LEN)*60)*6,sim+30)
   while(sim<to)step()
   render(M.min(time,LEN))
  }
  end?(ac.close(),D.body.append(panel)):requestAnimationFrame(loop)
 }
 requestAnimationFrame(loop)
}
})()
