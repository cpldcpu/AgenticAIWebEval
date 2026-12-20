(async()=>{
let D=document,M=Math,W=3840,H=2160,N=120,
i,j,p,t,F=36160,X=3553,L=35866
if(window.CAPW){W=CAPW;H=CAPH} //DEV
D.body.innerHTML=`<style>body{margin:0;background:#000}canvas,div{position:fixed;width:100%;height:100%;object-fit:contain}div{display:grid;place-content:center;color:white;background:linear-gradient(#00132455,#001324aa);text-align:center;font:6vw Georgia;letter-spacing:.3em;cursor:pointer}b{padding:1vw;font-size:2vw}b:hover{color:#fc8}</style><canvas id=C width=${W} height=${H}></canvas><div id=P>UNDERTOW<small style="font:1.2vw monospace;letter-spacing:.2em">SYNTHESIZING`
await new Promise(r=>setTimeout(r,30))
let g=C.getContext('webgl2',{antialias:false}),V='#version 300 es\n',q=[],f=g.createFramebuffer(),T=[],side=8,last=-1
g.getExtension('EXT_color_buffer_float')
g.bindFramebuffer(F,f)
for(i=0;i<7;i++){
 p=q[i]=g.createProgram()
 let s='#define PASS '+i+'\n'+SCENE_SRC
 ;[i==5?s:'void main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}',i==5?POST_SRC:s].map((c,k)=>{
 let h=g.createShader(35633-k);g.shaderSource(h,V+c);g.compileShader(h);g.attachShader(p,h)
 if(!g.getShaderParameter(h,35713))console.error(i,g.getShaderInfoLog(h)); //DEV
 })
 g.linkProgram(p)
 if(!g.getProgramParameter(p,35714))console.error(i,g.getProgramInfoLog(p)); //DEV
}
let widths=[128,512,1536,256,256,256,256,256,512,512,1344,W],
heights=[128,512,448,256,256,256,256,256,512,512,896,H]
for(i=0;i<11;i++){
 let a=i?X:32879,m=i==2||i>=5&&i<10?8:1
 g.activeTexture(33984+i);g.bindTexture(a,T[i]=g.createTexture())
 if(i)g.texStorage2D(X,m,34842,widths[i],heights[i])
 else g.texStorage3D(a,1,32856,128,128,128)
 g.texParameteri(a,10241,m>1?9987:9729)
 if(i==1||i==2)g.texParameteri(a,10243,33071)
}
let u=[],draw=(k,n,b=1,v=0)=>{
 p=q[k]
 let w=widths[n],h=heights[n],loc=s=>g.getUniformLocation(p,s)
 g.useProgram(p);g.bindFramebuffer(F,n==11?null:f)
 if(n&&n<11)g.framebufferTexture2D(F,36064,X,T[n],0)
 if(!n)g.framebufferTextureLayer(F,36064,T[0],0,v)
 g.viewport(0,0,w,h)
 g.uniform4fv(loc('R'),[t,w,h,v,...u])
 g.uniform1iv(loc('B'),[b,2,3,4,5,6,7,side,9,10].map(x=>x==n?11:x))
 if(k==5){
 g.clear(16384);g.enable(3042);g.blendFunc(1,1);g.drawArraysInstanced(0,0,448*448,6);g.disable(3042)
 }else g.drawArrays(4,0,3)
 if(n==2||n>=5&&n<10){g.activeTexture(33984+n);g.generateMipmap(X)}
}
for(i=0;i<128;i++)draw(0,0,1,i)
function fr(x){
 let r=(a,b)=>{let l=M.min(1,M.max(0,(x-a)/(b-a)));return l*l*(3-2*l)},
 storm=r(9,39)-r(46,57),dive=r(43,54)-r(72,81),rise=r(85,115),green=r(73,82)-r(90,104),
 e=.09+.26*r(0,36)+.3*dive-.343*rise-.16*green,
 h=.84+.88*storm-2.85*dive-5.8*(r(51,62)-r(66,75))+.56*rise,
 y=.66*r(47,54)-1.38*r(55,63)+1.21*r(65,73)-.59*r(73,81)+.04*rise
 t=x+51-M.max(0,x-78)**2/96
 u=[.24*M.cos(e),M.sin(e),.971*M.cos(e),.13+.405*storm-.09*(dive+green),
 ...[.016,.095,.212].map(k=>2.42*M.exp(-k/M.max(.054,e))),.66+1.53*storm+.66*green-.49*rise+.29*dive,h,y,[30,39,45].reduce((v,z)=>v+9*M.exp(-9*M.abs(x-z)),0),r(0,4)-r(113,120)]
 for(i=-1;i<16;i++)draw(1,4-(i&1),3+(i&1),i)
 for(i=0;i<3;i++)draw(2,5+i,4,64/10**i)
 draw(3,17-side,side,x<=last?30:x-last);side=17-side;last=x
 draw(4,1,2,1);draw(4,2)
 if(h<.7)draw(5,10)
 draw(6,11)
}
// 80 BPM, 40 bars. D minor opens into F major on the last ascent.
let rate=32000,audio=new AudioBuffer({length:rate*N,sampleRate:rate,numberOfChannels:2})
for(let ch of [-1,1]){
 let a=audio.getChannelData((ch+1)/2),S=M.sin,E=M.exp,
 note=(at,key,amp,duration,type=0,pan=0)=>{
  let w=461.3*2**(key/12)*(1+ch*.0017*(type==1?1:.18)),start=M.floor(at*rate)
  for(let n=0;n<duration*rate&&n+start<a.length;n++){
   let l=n/rate,x=l*w,b=E(-l*3),tail=M.min(1,(duration-l)*2)
   let z=type==1?(S(x+.31*S(l*4))+S(x*2.003)*.32+S(x*.998)*.45)*S(3.14*l/duration):
   type==3?S(x+.6*S(x*2.01)*b)*E(-l*2.4):type==2?S(x+19*(1-E(-l*33)))*E(-l*6):
   (S(x+.58*b*S(2.003*x))+.31*S(2.001*x)+.13*b*S(5.012*x))*E(-l*1.45)
   a[start+n]+=amp*(1+ch*pan)*tail*M.min(1,l*130)*z
  }
 }
 for(let bar=0;bar<36;bar++){
  let pace=bar>=32?2:1,t=bar*3+3*M.max(0,bar-32),r=[0,10,3,-2,0,10,7,10,0,3,10,-2,0,10,7,-2,0,0,10,10,3,-2,7,10,0,-2,3,10,0,10,3,-2,3,-2,10,3][bar],
  third=r==0||r==7?3:4,storm=bar>=6&&bar<16,high=bar>=24&&bar<30,
  chord=[0,7,12,bar>=16&&bar<24?14:12+third,19,24]
  for(let k=0;k<5;k++)note(t+k*.055,r+chord[k],k==0?.093:.042,3.8*pace,1,(k%3-1)*.26)
  if(storm||high){
   for(let k of [0,3,5,6])note(t+.375*k,-7,k?.26:.47,.8,2)
   for(let k=0;k<8;k++)note(t+.375*k,r+chord[[2,3,4,3,5,4,2,4][k]],.064,1.3,0,k%2?.46:-.46)
  }
  if(storm||high){
   for(let k=0;k<16;k++){
    let start=t*rate+6000*k
    for(let n=0;n<5000;n++)a[start+n]+=(M.random()-.5)*E(-n/(k%8==4?1700:550))*(k%8==4?.17:k%4==2?.069:.018)
   }
  }
  if(bar%2&&bar<28&&(bar<16||bar>=24)){
   for(let k=0;k<3;k++)note(t+1.125+k*.375,24+r+[7,third,0][k],.031,2.1,3,ch*.04-.25)
  }
  if(bar%2==0){
   // Each two-bar call lands on the next harmony. Leave space below the surface.
   let phrase=[
    [24,19,15,19,22],[27,22,19,17,14],[24,19,27,24,22],[19,22,26,29,26],
    [19,24,27,31,27],[29,26,22,26,29],[31,27,24,19,22],[26,22,19,22,26],
    [12,19,24],[10,17,22],[15,22,19,17],[19,22,26,29],
    [24,26,27,31,29],[27,31,34,31,29],[31,27,24,19,22],[27,31,34,31,29],[31,27,22,19,17],[29,26,22,26,27]
   ][bar/2],beats=storm?[0,1,2,4,8]:bar>=16&&bar<24?[0,4,9,12]:bar==34?[0,2,4,6,8]:[0,3,4,6,9]
   phrase.forEach((v,k)=>note(t+.375*pace*beats[k],v,bar>=30?.07:k==0?.115:.092,storm?1.8:3,0,.13*S(k)))
  }
 }
 for(let j of [30,39,45]){
  note(j,-14,.45,1.6,2)
  for(let n=0;n<9;n++)note(j+.07*n,-18+n%3,.12,1,2)
 }
 let low=0,noise=0
 for(i=0;i<a.length;i++){
  let l=i/rate,v=E(-((l-39)**2)/116),wet=M.min(1,M.max(0,(l-47)*2),M.max(0,(78-l)*.45))
  noise+=.18*(M.random()-.5-noise)
  let dry=a[i]+noise*(.043+.30*v)*(.74+.26*S(l*2))
  low+=(dry-low)*(.61-.585*wet)
  a[i]=low+.13*(a[i-3241+ch*317]||0)+.29*(a[i-18000-ch*252]||0)+.24*(a[i-7643+ch*773]||0)
 }
 for(i=0;i<a.length;i++)a[i]=M.tanh(a[i]*1.65)*M.min(1,i/rate,(a.length-i)/rate/8)
}
fr(0)
window.audio=audio;window.fr=fr;window.cv=C;window.gl=g; //DEV
if(window.CAP)return; //DEV
let panel=P,levels=[360,540,720,900,1080,1440,2160],idx=levels.indexOf(+location.hash.slice(1))
if(idx<0)idx=location.hash=='#1920'?4:6
function title(step=0){
 idx=M.max(0,M.min(6,idx+step))
 if(!step)fr(5)
 P.firstElementChild.innerHTML='LATENT 69 &nbsp; / &nbsp; CLICK TO PLAY &nbsp; / <b>&larr;</b>'+levels[idx]+'p<b>&rarr;</b>'
}
onkeydown=e=>{
 if(panel.isConnected&&e.key.startsWith('Arrow'))title(e.key=='ArrowLeft'?-1:1)
}
title()
panel.onclick=async e=>{
 if(e.target.tagName=='B')return title(e.target.nextSibling?-1:1)
 C.height=heights[11]=levels[idx]
 C.width=widths[11]=C.height*16/9
 let due=FRAME_PACER(),ac=new AudioContext(),sc=ac.createBufferSource()
 sc.buffer=audio;sc.connect(ac.destination)
 D.body.requestFullscreen().catch(()=>0);panel.remove()
 await ac.resume();let start=ac.currentTime;sc.start()
 function loop(now){let x=ac.currentTime-start
 if(due(now)||x>=N)fr(x)
 if(x<N)requestAnimationFrame(loop)
 else{ac.close();D.body.append(panel);title()}
 }
 requestAnimationFrame(loop)
}
})()
