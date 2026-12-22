(async()=>{
let D=document,M=Math,W=1920,H=1080,Z=60/124,S=48e3,N=130*S,i,j,k,t,
r=M.random,cl=(x,a=0,b=1)=>M.min(b,M.max(a,x)),ss=(a,b,x)=>(x=cl((x-a)/(b-a)),x*x*(3-2*x));
if(window.CAPW){W=CAPW;H=CAPH} //DEV
D.body.innerHTML=`<style>body{margin:0;background:#000}canvas,div{position:fixed;width:100%;height:100%;object-fit:contain}div{display:grid;place-content:center;text-align:center;color:#fb6;font:900 2vw Arial;cursor:pointer}</style><canvas id=C width=${W} height=${H}></canvas><div id=P>LAYING 71 EGGS`;
await new Promise(q=>setTimeout(q,30));

// ---- the clutch: every egg keeps a list of the beats it clicks on ----
let KN=[252,254.5,256,256.75,257.5,258.5,259],eggs=[],CL=[0,.75,1.5,2.5,3];
for(j=-5;j<6;j++)for(i=-5;i<6;i++)eggs.push({i,j,on:M.hypot(i-.2,j-.2)<4.75,r:M.hypot(i,j),k:[],p:r(),f:.55+.9*r(),n:81+[0,3,5,7,10,12,15,17,19][(i*4+j*7+99)%9]});
let live=eggs.filter(e=>e.on),odd=eggs[60],lead=eggs[61];
// alone
lead.k=[2,6,10,12,14];
// 16-64: pulse-coupled clocks. Each is pulled towards the mean phase of the clutch, the first one keeps the beat
for(t=16;t<64;t+=.02){
 let x=0,y=0,g=ss(26,58,t);
 lead.p=t%1;
 for(let e of live)if(e!=odd)x+=M.cos(e.p*6.2832),y+=M.sin(e.p*6.2832);
 x+=70*g*M.cos(t*6.2832);y+=70*g*M.sin(t*6.2832);
 let m=M.atan2(y,x)/6.2832,c=M.hypot(x,y)/70;
 for(let e of live)if(e!=odd){
  if(e!=lead)e.p+=.02*((e.f+(1-e.f)*g)+c*g*4*M.sin((m-e.p)*6.2832));
  if(e.p>=1){e.p-=1;if(t>16+e.r*2.2)e.k.push(t)}
 }
}
for(let e of live){
 if(e!=odd)for(t=64;t<79;t+=t<72?1:t<76?.5:.25)e.k.push(t);
 for(t=48;t<248;t+=4)for(let c of CL)if(t>183||e==odd&&(t<76||t>155&&t<172))e.k.push(t+c);
 if(e!=odd)for(t=80;t<144;t+=2)e.k.push(t+(e.i+e.j&1));
 if(e==odd)e.k.push(149,150.5,175.5,177);
 else for(t=160;t<176;t+=4)e.r<(t-150)/3&&CL.map(c=>e.k.push(t+c+(t<168?2:0)));
 e.k.sort((a,b)=>a-b)
}

// ---- sound ----
let A=[],au,G={},hz=m=>2764.6*2**((m-69)/12),
nz=()=>r()*2-1,q=0,
// voices: a function of time, angular frequency and length, then the usual length in seconds.
// Capitals are drums: Click, Kick, Hat, Snap. Small letters are ducked by the kick: bass, piano, trumpet, chick, drone, rise
V={
 C:[(t,w)=>(M.sin(w*t)+.5*M.sin(w*t*2.52))*M.exp(-t*(18+w/300))+nz()*M.exp(-t*700)*.6,.3],
 K:[t=>M.sin(308*t+56*(1-M.exp(-t*30)))*M.exp(-t*6)+nz()*M.exp(-t*300)*.3,.45],
 H:[(t,w)=>{let n=nz(),o=n-q;q=n;return o*M.exp(-t*w/40-t*2)},.3],
 S:[t=>{let n=nz();q+=(n-q)*.45;return (n-q)*(M.exp(-t*18)+M.exp(-M.abs(t-.012)*300)+M.exp(-M.abs(t-.024)*300))},.3],
 b:[(t,w)=>M.tanh((M.sin(w*t)+.5*M.sin(2*w*t)*M.exp(-t*5)+.35*M.sin(3*w*t)*M.exp(-t*12))*1.6)*M.min(1,t*300)*M.exp(-t*2.6)*cl((.5-t)*30),.5],
 p:[(t,w)=>{let o=0,k=1;for(;k<11&&w*k<9e4;k++)o+=M.sin(k*w*t*(1+2e-4*k*k)+k)*M.exp(-t*(2.2+k*1.3))/k**.9;return o*M.min(1,t*500)+nz()*M.exp(-t*260)*.12},1.1],
 t:[(t,w,l)=>{let o=0,k=1,b=3+9*M.min(1,t*14)*M.exp(-t*1.5),v=w*(t+.0011*M.sin(34*t)*cl(t*4-.8)/3);for(;k<15;k++)o+=(M.sin(k*v)+M.sin(k*v*1.004+k))/k/(1+(k/b)**4);return o*M.min(1,t*50)*cl((l-t)*22)},0],
 c:[(t,w,l)=>{let v=w*(t+.012*M.exp(-t*45)-.0004*M.cos(38*t)*cl(t*5));return (M.sin(v)+.28*M.sin(2*v)+.1*M.sin(3*v))*M.min(1,t*120)*cl((l-t)*16)*(.55+.45*M.exp(-t*9))},0],
 d:[(t,w,l)=>{let o=0,k=1;for(;k<8;k++)o+=(M.sin(k*w*t*.997+k)+M.sin(k*w*t*1.003+k*k)+M.sin(k*w*t))/k**1.7;return o*ss(0,.9,t)*ss(0,.9,l-t)},0],
 r:[(t,w,l)=>{q+=(nz()-q)*(.02+.6*(t/l)**2);return q*(t/l)**2.5},0]
},
// play voice v at beat b
play=(v,b,m,g,p=0,l=V[v][1])=>{
 let key=v+m+l,n=l*S|0,a=G[key],f=hz(m),o=b*Z*S|0,x,y;
 if(!a){a=G[key]=new Float32Array(n);for(k=0;k<n;k++)a[k]=V[v][0](k/S,f,l)}
 x=A[k=v<'a'?0:2];y=A[k+1];
 for(k=0;k<n;k++)x[o+k]+=a[k]*g*(1-p),y[o+k]+=a[k]*g*(1+p)
},
CH=[[41,57,60,64,69],[43,59,62,65,71],[40,55,59,62,67],[45,57,60,64,67]],
// both tunes, 16 steps a bar, a letter is a MIDI note. The first is all quarters, the second starts its notes on the clave
sq=["Q...Q...T...Q...","S...S...V...S...","S...S...O...S...","T...Q...L......."],
tu=["Q..O..L...H.J...","J..J..L...O.....","O..L..J...G.J...","H.....L...E.H.J.","Q..Q..T...S.Q...","S..Q..O...J.L...","O..S..O...L.J...","L.....J...H.E..."];
{A=[1,1,1,1].map(_=>new Float32Array(N+S*4));
 let b,s,c,u,n,d,B;
 for(let e of live)for(t of e.k){
  let g=t<16?.5:t<80?.08-.066*ss(20,60,t):0,x=e.i/6;
  if(e==odd)t<183&&play('C',t,t<80?88:(n=tu[(t/4|0)%8].charCodeAt(t%4*4))>46?n:76,t<64?.22+(t-48)*.012:t<80?.42:.6);
  else if(g)play('C',t,e.n,g*(.7+r()*.5),x);
  else if(t>159&&t<177)play('C',t,e.n,.016,x);
 }
 for(b=0;b<20;b++)b!=19&&[0,.6].map((o,x)=>play('K',b*4+o,0,.45-x*.15));
 for(b=0;b<66;b++){
  c=CH[(B=b>43?b+2:b)%4];u=b>53&&b<63?2:0;let T=b*4,sqr=b>19&&b<36,fin=b>45&&b<62;
  // pads
  if(b>5&&b<19||b>37&&b<44)for(n of c)play('d',T,n,b<20?.012+b*.0012:.03,(n%5-2)/4,Z*4+.6);
  if(b>1&&b<6)play('d',T,45,.03,0,Z*4+.6);
  for(s=0;s<16;s++){
   t=T+s/4;
   if(sqr||fin||b>15&&b<19){if(s%4==0)play('K',t,0,b<19?.35+.1*(b-16):.72)}
   if(sqr||fin){
    if(s%8==4)play('S',t,0,.42,.1);
    play('H',t,s%4==2?52:76,s%4==2?.34:.12+.06*(s%2),.2);
    // chords: the square party stabs off the beat, the last one plays a montuno
    if(sqr&&s%4==2&&b>21)for(n of c.slice(1))play('p',t,n+12,.13,(n%5-2)/5,.3);
    d='1.32.4.3.2.4.3.2'[s];if(fin&&d>'.')[0,12,24].map(x=>play('p',t,c[x?d:1]+u+x,.13,x/40-.4,.7));
    // bass: on the beat with the kick for the square, tumbao for the clave
    if(sqr&&(s%4==2||s==15))play('b',t,c[0],.27,0,.24);
    if(fin&&(s==3||s==6||s==11||s==14))play('b',t,(s>13?CH[(B+1)%4]:c)[0]+u+(s==6?7:0),.33,0,.4);
    if(fin){if(s%8==3||s%8>5)play('C',t,s%8==3?57:s%8==6?52:50,.4,-.35);
     if(CL.includes(s/4))play('C',t,88,.3,.4);
    }
   }
   // tunes: chicks sing first, brass answers
   n=sqr&&b>23?sq[b%4]:fin?tu[B%8]:'.';
   if(n[s]>'.'){for(d=1;n[s+d]=='.';d++);
    n=n.charCodeAt(s)+u;
    play('c',t,sqr?n:n+12,sqr?.34:.2,.15,M.min(d,4)*Z/4);
    if(fin)play('t',t,n-12,b>53?.17:.14,-.2,M.min(d,5)*Z/4),b>53&&play('t',t,n,.1,.35,M.min(d,5)*Z/4)
   }
   if((b==19||b==35||b==43||b==53)&&s>7&&s<14)play('S',t,0,.1+s*.02);
  }
 }
 [80,112,128,184,200,216,248].map(b=>play('H',b,0,.3,0,2));
 play('r',68,0,.5,0,Z*10);play('r',168,0,.35,0,Z*7);
 // the hatchling says hello, everybody answers
 [[178,81],[178.5,88],[180,81],[180.5,86],[180.75,88]].map(([b,n])=>play('c',b,n,.3,0,.2));
 for(let e of live)e!=odd&&[0,.5].map(o=>play('c',182+o+r()*.06,[72,76,79,84,88][(e.i+e.j*2+20)%5],.022,e.i/6,.2));
 // the last chord, and the biggest egg of all
 for(n of [38,50,57,62,66,69,74])play('t',248,n,.07,(n%5-2)/4,.5),play('p',248,n+12,.1,(n%7-3)/6,1.1);
 play('K',248,0,.9);
 KN.map((b,x)=>(play('C',b,38,.7),play('K',b,0,.6)));
 play('d',250,38,.06,0,5.2);
 // ducking, reverb, limiter
 let [L,R,a,e]=A;
 for(i=0;i<N;i++){t=i/S/Z;let d=t>=80&&t<144||t>=184&&t<248?1-.55*M.exp(-(t%1)*5):1;a[i]*=d;e[i]*=d}
 au=new AudioBuffer({length:N,numberOfChannels:2,sampleRate:S});
 for(let c=0;c<2;c++){
  let dl=[1557,1889,2333,2933].map(n=>[new Float32Array(n+c*37),0,0]),ap=[556,341].map(n=>[new Float32Array(n+c*13),0]),out=au.getChannelData(c);
  for(i=0;i<N;i++){
   t=i/S/Z;
   let wet=t<80||t>144&&t<184||t>247?.55:.22,x=(A[c][i]*.6+A[2+c][i])*.27*wet,y=0;
   for(let d of dl){let b=d[0],v=b[d[1]];d[2]+=(v-d[2])*.45;b[d[1]]=x+d[2]*.86;d[1]=(d[1]+1)%b.length;y+=v}
   for(let d of ap){let b=d[0],v=b[d[1]];b[d[1]]=y+v*.5;y=v-y*.5;d[1]=(d[1]+1)%b.length}
   (window.pre||=[])[t/4|0]=M.max(pre[t/4|0]||0,M.abs(A[c][i]+A[2+c][i]+y)*.6); //DEV
   out[i]=M.tanh((A[c][i]+A[2+c][i]+y)*.6)*.92*ss(262,259.6,t)
  }
 }
}
window.audio=au; //DEV

// ---- picture ----
let g=C.getContext('webgl2'),X=3553,F=36160,
prog=f=>{let p=g.createProgram();
['#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}',f].map((c,j)=>{let h=g.createShader(35633-j);g.shaderSource(h,c);g.compileShader(h);g.attachShader(p,h);
if(!g.getShaderParameter(h,35713))console.error(j,g.getShaderInfoLog(h)); //DEV
});g.linkProgram(p);return p},
tex=(u,n)=>{g.activeTexture(33984+u);g.bindTexture(X,n=g.createTexture());g.texParameteri(X,10242,33071);g.texParameteri(X,10243,33071);return n},
fb=g.createFramebuffer(),sc=prog(SCENE_SRC),po=prog(POST_SRC);
g.getExtension('EXT_color_buffer_float');
let T0=tex(0);g.texStorage2D(X,9,34842,W,H);g.bindFramebuffer(F,fb);g.framebufferTexture2D(F,36064,X,T0,0);
tex(1);
let x=C.cloneNode().getContext('2d'),was;
x.canvas.width=1920;x.canvas.height=1080;x.textAlign='center';x.lineJoin='round';
// words: big rounded letters, a small line above
function words(s,o,z,X0=960,y=970){
 if(s==was)return;was=s;
 x.clearRect(0,0,1920,1080);
 [[s,z,y],[o,45,y-z]].map(([w,z,y])=>[['#2a1020',4],['#ffe9c4',14]].map(([f,k])=>{
  x.font=`900 ${z}px Arial`;x.letterSpacing=z/7+'px';x.lineWidth=z/k;x.strokeStyle=x.fillStyle=f;x.strokeText(w,X0,y);x.fillText(w,X0,y)}));
 g.activeTexture(33985);g.texImage2D(X,0,6408,6408,5121,x.canvas);g.generateMipmap(X)
}
let GR='FABLE,SONNET,HAIKU,ASTRA,SOL,ARGON,KIMI,QWEN,DEEPSEEK,MISTRAL,GLM,GROK'.split(','),
// bar, target x and z, yaw, pitch, distance, then yaw and distance per bar. Zoom and target height follow from the distance
cam=[
[0,1.6,-.4,-.25,.08,3.2,.02,-.05],
[4,2,0,.2,.35,6.5,.09,1.1],
[8,0,0,.6,.6,15,.07,.5],
[12,0,0,.35,.12,2.3,.06,-.04],
[16,0,0,.2,.4,9,.1,1.2],
[18,2.4,0,.4,.1,3.4,.1,-.2],
[20,0,0,.1,.35,9,.05,2.2],
[22,2.4,2.4,.3,.06,4.4,.1,-.2],
[24,0,0,0,.5,17,.12,0],
[26,-4.8,0,-1.2,.08,5,.12,0],
[28,0,0,0,1.35,19,.2,-1],
[30,2.4,-2.4,2.2,.1,4.6,-.12,0],
[32,0,0,1.2,.25,10,.2,.3],
[34,0,0,2.5,.3,8,.1,-1],
[36,0,0,.4,.5,8,.03,-.4],
[40,0,0,.5,.07,2.1,.02,-.02],
[44,0,0,.55,.05,2.1,.02,-.02],
[46,0,0,-.1,.2,5,.06,3],
[48,2.4,2.4,.4,.05,4.4,.12,0],
[50,0,0,.3,.6,16,.2,0],
[54,0,0,.4,.3,12,.15,-.5],
[56,-2.4,2.4,-.5,.05,4.6,.15,0],
[58,0,0,1,1,19,.15,2],
[60,0,0,1.3,.7,32,.12,12],
[62,0,0,1.54,.4,62,.06,1.5]],
// light: bar, sun, sky top rgb, horizon rgb, sun height, stars
lit=[
[0,0,0,.01,.02,.01,.01,.02,.3,0],
[14,0,0,.01,.02,.01,.01,.03,.3,0],
[20,.05,.03,.03,.1,.2,.07,.08,.2,0],
[20,1.6,.05,.33,.62,.85,.24,.2,.9,0],
[34,1.5,.07,.28,.62,.95,.28,.17,.6,0],
[37,.12,.05,.05,.16,.3,.12,.16,.25,.1],
[44,.08,.03,.03,.1,.2,.07,.1,.2,.3],
[44,1,.1,.16,.5,1,.35,.2,.5,0],
[52,1.2,.1,.07,.36,1,.2,.12,.28,0],
[54,.5,.01,.02,.08,.14,.05,.15,.3,.5],
[60,.5,.01,.01,.04,.06,.03,.08,.4,1],
[66,.3,0,.01,.02,.03,.02,.05,.4,1]],
u=new Float32Array(512),
// last entry of a sorted list up to beat t
near=(l,t)=>l.findLast(v=>v<=t)??-99;
function fr(sec){
 let b=sec/Z,B=b/4,s=cam.findLast(c=>c[0]<=B),d=B-s[0],e,di=s[5]+s[7]*d,yaw=s[3]+s[6]*d,pi=s[4]+.02*d,ty=di<7?.95:di<25?0:-di/3.2,
 n=lit.findLastIndex(c=>c[0]<=B),l0=lit[n],l1=lit[n+1]||l0,f=(B-l0[0])/(l1[0]-l0[0]||1),L=l0.map((v,i)=>v+(l1[i]-v)*f),
 cx=s[1]+di*M.sin(yaw)*M.cos(pi),cy=ty+di*M.sin(pi),cz=s[2]+di*M.cos(yaw)*M.cos(pi);
 for(i=0;i<121;i++){
  e=eggs[i];
  let gl=M.exp((near(e.k,b)-b)*(b<64||e==odd?2.6:4)),st=e.on?0:-1,hop=0,y,h=e==odd?176:80;
  if(e.on){
   if(e==odd&&b<144)gl*=b<48?0:.8;
   st=e==odd?ss(163,176,b)*.99:ss(63,79,b)*.99;
   if(b>=h){
    st=1;
    y=M.atan2(cx-e.i*2.4,cz-e.j*2.4);
    let c=b,v,w;
    if(b>143&&b<184){y=M.atan2(-e.i,-e.j);if(e==odd)y=.2}
    if(b<h+2)hop=3*(v=(b-h)/2)*(1-v);
    else if(b<144||b>=184&&b<250){
     if(b>=96&&b<112)c-=e.r*.22;
     if(b>=112&&b<128)c+=e.i+e.j&1;
     if(b<184){v=c%1;w=b>=112&&b<128?(c/1|0)%2?0:.7:.42}
     else{c-=b>=200&&b<216||b>232?e.r*.12:0;let q=(c+400)%4,z=[...CL,4].findLastIndex(v=>v<=q);v=(q-CL[z])/((CL[z+1]||4)-CL[z]);w=.65*((CL[z+1]||4)-CL[z])**1.4}
     hop=w*4*v*(1-v)
    }else hop=gl*.12;
    if(hop<.06)hop-=.16*(1-hop/.06)*(b>144&&b<184?.3:1);
    if(b>250)hop=0
   }
   }
  u.set([gl,st,hop,y||i],i*4)
 }
 y=1.2;
 let sh=L[8];
 u[480]=.6*M.exp(-(b+2)%4*2);y=near(KN,b);u[483]=b>260.7?-9:M.exp((near([80,176,248],b)-b)*3)*.9;u[482]=M.exp((y-b)*1.5)*(.5+ss(252,259,y));
 u.set([sec,W,H,di<6?.02:.008,
 cx,cy,cz,di<3?1.35:1.9,s[1],ty,s[2],0,
 M.sin(y)*M.cos(sh),M.sin(sh),M.cos(y)*M.cos(sh),L[1],
 L[2],L[3],L[4],25*ss(252,259.5,b),L[5],L[6],L[7],L[9],
 b<96?0:b<176?ss(96,98,b)*1.1:1.1,0,b<184?0:b<216?.3:1.3,0],484);
  b>=6&&b<15.5?words('CLUTCH','LATENT 71',200,630,620):b>=96&&b<144?words(GR[(b-96)/4|0],'',90):b>=178&&b<184?words('HELLO','',150):b>=224&&b<232?words('CLAUDE OPUS 5.6','CODE + ART + MUSIC',96):words('','',9);
 [[sc,fb],[po,null]].map(([p,f],i)=>{
  g.bindFramebuffer(F,f);g.useProgram(p);g.viewport(0,0,W,H);
  g.uniform4fv(g.getUniformLocation(p,'R'),u);
  g.uniform1i(g.getUniformLocation(p,'B'),1);
  g.drawArrays(4,0,3);
  if(!i){g.activeTexture(33984);g.generateMipmap(X)}
 })
}
g.activeTexture(33984);g.texParameteri(X,10241,9987);
fr(0);
window.fr=fr;window.cv=C;window.gl=g; //DEV
if(window.CAP)return; //DEV
let panel=P,title=()=>{fr(5);panel.innerHTML='<p style="margin-top:42vw">CLICK TO HATCH'};
title();
panel.onclick=()=>{
 let due=FRAME_PACER(),ac=new AudioContext(),n=ac.createBufferSource(),st;
 panel.remove();D.body.requestFullscreen().catch(_=>0);
 n.buffer=au;n.connect(ac.destination);
 ac.resume().then(()=>{n.start();st=ac.currentTime;
 requestAnimationFrame(function lp(w){let q=ac.currentTime-st;if(due(w)||q>=127)fr(M.min(q,127));q<127?requestAnimationFrame(lp):(ac.close(),D.body.append(panel),title())})})
}
})()
