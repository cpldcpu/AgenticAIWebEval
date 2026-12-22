(async()=>{
let D=document,M=Math,W=3840,H=2160,N=120,
i,j,p,t,F=36160,X=3553,L=35866
if(window.CAPW){W=CAPW;H=CAPH} //DEV
D.body.innerHTML=`<style>body{margin:0;background:#000}canvas,div{position:fixed;width:100%;height:100%;object-fit:contain}div{display:grid;place-content:center;color:white;background:linear-gradient(#00132455,#001324aa);text-align:center;font:6vw Georgia;letter-spacing:.3em;cursor:pointer}b{padding:1vw;font-size:2vw}b:hover{color:#fc8}</style><canvas id=C width=${W} height=${H}></canvas><div id=P>WHITEOUT<small style="font:1.2vw monospace;letter-spacing:.2em">SYNTHESIZING`
await new Promise(r=>setTimeout(r,30))
let g=C.getContext('webgl2',{antialias:false}),V='#version 300 es\n',q=[],f=g.createFramebuffer(),T=[]
g.getExtension('EXT_color_buffer_float')
g.bindFramebuffer(F,f)
for(i=0;i<6;i++){
 p=q[i]=g.createProgram()
 let s='#define PASS '+i+'\n'+SCENE_SRC
 ;['void main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}',s].map((c,k)=>{
 let h=g.createShader(35633-k);g.shaderSource(h,V+c);g.compileShader(h);g.attachShader(p,h)
 if(!g.getShaderParameter(h,35713))console.error(i,g.getShaderInfoLog(h)); //DEV
 })
 g.linkProgram(p)
 if(!g.getProgramParameter(p,35714))console.error(i,g.getProgramInfoLog(p)); //DEV
}
let widths=[128,512,2048,256,256,256,256,256,1920,W],
heights=[128,512,576,256,256,256,256,256,2160,H]
for(i=0;i<9;i++){
 let a=i?X:32879,m=i==2||i>=5&&i<8?8:1
 g.activeTexture(33984+i);g.bindTexture(a,T[i]=g.createTexture())
 if(i)g.texStorage2D(X,m,34842,widths[i],heights[i])
 else g.texStorage3D(a,1,32856,128,128,128)
 g.texParameteri(a,10241,m>1?9987:9729)
 if(i==1||i==2||i==8)g.texParameteri(a,10243,33071)
}
let u=[],draw=(k,n,b=1,v=0)=>{
 p=q[k]
 let w=widths[n],h=heights[n],loc=s=>g.getUniformLocation(p,s)
 g.useProgram(p);g.bindFramebuffer(F,n==9?null:f)
 if(n&&n<9)g.framebufferTexture2D(F,36064,X,T[n],0)
 if(!n)g.framebufferTextureLayer(F,36064,T[0],0,v)
 g.viewport(0,0,w,h)
 g.uniform4fv(loc('R'),[t,w,h,v,...u])
 g.uniform1iv(loc('B'),[b,2,3,4,5,6,7,8,9,10].map(x=>x==n?11:x))
 g.drawArrays(4,0,3)
 if(n==2||n>=5&&n<8){g.activeTexture(33984+n);g.generateMipmap(X)}
}
for(i=0;i<128;i++)draw(0,0,1,i)
function fr(x){
 let r=(a,b)=>{let l=M.min(1,M.max(0,(x-a)/(b-a)));return l*l*(3-2*l)},
 j=M.min(4,x/24|0),l=x-j*24,d=r(70,98),e=.31-.27*r(39,70),a=[.76,-.85,.56,-.22,.65][j]
 t=x
 u=[M.sin(a)*M.cos(e),M.sin(e),M.cos(a)*M.cos(e),.19+.1*M.sin(x*.14)-.36*d,
 ...[.016,.095,.212].map(k=>2.3*M.exp(-k/e)),j,
 [35-l*.94,4-l*.09,4+l*.19,4,1.35][j],[-.65+l*.016,.115,.072,.126,.06+l*.013][j],d,r(0,4)-r(114,120)]
 for(i=-1;i<16;i++)draw(1,4-(i&1),3+(i&1),i)
 for(i=0;i<3;i++)draw(2,5+i,4,64/10**i)
 draw(4,1,2,1);draw(4,2);draw(3,8);draw(5,9)
}
let audio=new AudioBuffer({length:N*32000,sampleRate:32000,numberOfChannels:2})
{let S=32000,T=N*S,L=audio.getChannelData(0),R=audio.getChannelData(1),A=new Float32Array(T+S*9),B=new Float32Array(T+S*9),r=M.random,Q=":FMPTU6FIMRU=IMPTW<HKPRW?KNRUY6IMRTY5HMPTW5HKRTY:JMQTY:JMOTY",F=m=>6.283*440*2**((m-69)/12)/S,i,t,p=0,
// Soft piano and glass. Q stores six pitches per chord with an offset of 20.
Z=(t,m,v,b,p)=>{let f=F(m),s=t*S|0,D=v,G=1,q=1-(b?.45:.85)/S,k,d,y;for(k=0;k<S*7&&s+k<T;k++){D*=q;G*=.998;d=D*D/v;y=b?M.sin(f*k)*D+.4*M.sin(f*2.76*k)*d+.2*M.sin(f*5.4*k)*d*d/v:(M.sin(f*k)*D+.5*M.sin(f*2.003*k)*d+.2*M.sin(f*3.01*k)*d*D/v)*(1-G);L[s+k]+=y*(1-p);R[s+k]+=y*p;A[s+k+1600]+=y*(1-p);B[s+k+1600]+=y*p}};
// Detuned strings overlap the next chord by five seconds.
for(let k=0;k<10;k++)for(let j=0;j<(k>5?7:6);j++){let m=Q.charCodeAt(k*6+(j>5?5:j))-20+(j>5?12:0),f=F(m)/6.283,a=k*12-2.5,b=a+17,g=j?j>5?.025:.045:.06,w=r()*9,p1=r(),p2=r(),p3=r(),p4=r(),l=0,n=0,o=0,u=0;
for(i=M.max(0,a*S|0);i<M.min(T,b*S);i++){t=i/S;let E=M.min(1,(t-a)/5,(b-t)/5)*g,v=f*(1+.003*M.sin(t*4.7+w)),c=.12+.05*M.sin(t*.37+w)+k*.017,s=j?0:M.sin(f*3.1416*i)*1.5;
p1=(p1+v*1.003)%1;p2=(p2+f*.997)%1;p3=(p3+v*.998)%1;p4=(p4+f*1.002)%1;
l+=(p1+p2-1-l)*c;n+=(l-n)*c;o+=(p3+p4-1-o)*c;u+=(o-u)*c;
L[i]+=(n+s)*E;R[i]+=(u+s)*E;A[i]+=n*E;B[i]+=u*E}}
// Piano calls, bell replies and a major turn for the arch.
for(let k=0;k<10;k++){let c=k<8?[0,2,3,5,7,8,10]:[0,2,4,5,7,9,11],n="4557475674"[k],h="2022022220".charCodeAt(k)-50,e=k>8?1.46:.75,x=k*12+(k?.3:3),j;
for(j=0;j<n;j++){let d=(k%2?"8645724":"4789864").charCodeAt(j)-48+h,m=62+12*(d/7|0)+c[d%7],s=x+("02347:<".charCodeAt(j)-48)*e*(1+j*.03)+r()*.07,v=(.165+.104*M.sin(j/n*3.14)+.06*r())*(k<2?.8:1),o=.5+(m-74)/50+(r()-.5)*.2;Z(s,m,v,0,o);k>1&&k<9&&Z(s+e*1.5,m+12,v*.14,1,1-o)}
for(j=0;j<(k>8?6:k>5?(k-5)*7:0);j++)Z(k*12+r()*(k>8?6:11),Q.charCodeAt(k*6+1+r()*5|0)+4,.018+.024*r(),1,r())}
Z(114,50,.2,0,.45);Z(115.4,81,.07,1,.6);
// Wind and ice fractures
let w=[5,3,6,2,2,1],a=0,b=0,c=0,d=0;
for(i=0;i<T;i++){t=i/S;let x=t/24,q=x|0,g=(w[q]+(w[q+1]-w[q])*(x-q))*.008*(.2+(.5+.5*M.sin(t*.29+2*M.sin(t*.13)))**2),f=.12+.08*M.sin(t*.21+3*M.sin(t*.05)),h=.12+.08*M.sin(t*.19+2+3*M.sin(t*.06));
a+=f*b;b+=f*(r()-.5-a-.3*b);c+=h*d;d+=h*(r()-.5-c-.3*d);L[i]+=b*g;R[i]+=d*g;A[i]+=d*g;B[i]+=b*g}
for(let j=0;j<19;j++){let s=(r()**1.5*80+2)*S|0,o=r(),z=0;for(let k=0;k<S*2;k++){let u=k/S,y=(r()<.1*M.exp(-u*6)?r()-.5:0)*M.exp(-u*2)*.066+M.sin(k*.009*(1-u*.2))*M.exp(-u*4)*.022;z+=(y-z)*.5;L[s+k]+=z*(1-o);R[s+k]+=z*o;A[s+k]+=z*.8;B[s+k]+=z*.8}}
// Eight damped delays and three all-pass stages per channel
for(let c=0;c<2;c++){let I=c?B:A,O=c?R:L,D=[2557,2789,3011,3299,3533,3797,4021,4253].map(n=>[new Float32Array(n+c*41),0,0]),P=[556,441,341].map(n=>[new Float32Array(n+c*13),0]);
for(i=0;i<T;i++){let x=I[i]*.1,y=0;for(let d of D){let b=d[0],v=b[d[1]];d[2]+=(v-d[2])*.4;b[d[1]]=x+d[2]*.92;d[1]=(d[1]+1)%b.length;y+=v}for(let q of P){let b=q[0],v=b[q[1]];b[q[1]]=y+v*.5;y=v-y*.5;q[1]=(q[1]+1)%b.length}O[i]+=y*.5}}
for(i=0;i<T;i++){t=i/S;let g=M.min(1,t/3,(N-t)/11);g*=g;L[i]*=g;R[i]*=g;p=M.max(p,M.abs(L[i]),M.abs(R[i]))}
for(i=0;i<T;i++){L[i]=M.tanh(L[i]*2/p)*.95;R[i]=M.tanh(R[i]*2/p)*.95}}

fr(0)
window.audio=audio;window.fr=fr;window.cv=C;window.gl=g; //DEV
if(window.CAP)return; //DEV
let panel=P,levels=[360,540,720,900,1080,1440,2160],idx=levels.indexOf(+location.hash.slice(1))
if(idx<0)idx=location.hash=='#1920'?4:6
function title(step=0){
 idx=M.max(0,M.min(6,idx+step))
 if(!step)fr(34)
 P.firstElementChild.innerHTML='LATENT 70 &nbsp; / &nbsp; CLICK TO PLAY &nbsp; / <b>&larr;</b>'+levels[idx]+'p<b>&rarr;</b>'
}
onkeydown=e=>{
 if(panel.isConnected&&e.key.startsWith('Arrow'))title(e.key=='ArrowLeft'?-1:1)
}
title()
panel.onclick=async e=>{
 if(e.target.tagName=='B')return title(e.target.nextSibling?-1:1)
 C.height=heights[9]=levels[idx]
 C.width=widths[9]=C.height*16/9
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


