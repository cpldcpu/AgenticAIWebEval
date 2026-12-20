(async()=>{
let W=1920,H=1080,i=0,k,s,z=0,F,t,D=document,M=Math,N=6720e3,Y=1641,L=22500;
if(window.CAPW){W=CAPW;H=CAPH} //DEV
D.body.innerHTML=`<style>body{margin:0;background:#000}canvas,div{position:fixed;inset:0;width:100%;height:100%}canvas{object-fit:contain}#P{display:grid;place-content:center;text-align:center;color:#fdb;font:5vw Georgia;letter-spacing:.25em;cursor:pointer;text-shadow:0 0 2vw #b43}p{font:700 1vw Consolas,monospace;letter-spacing:.4em;color:#fa8;text-shadow:none}</style><canvas id=C width=${W} height=${H}></canvas><div id=P>THE LAST LIGHT<p id=S>LOADING`;
await new Promise(q=>setTimeout(q,30));
let g=C.getContext('webgl2'),Q=f=>{let p=g.createProgram();
['#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}',f].map((c,j)=>{let h=g.createShader(35633-j);g.shaderSource(h,c);g.compileShader(h);g.attachShader(p,h);
if(!g.getShaderParameter(h,35713))console.error(j,g.getShaderInfoLog(h)); //DEV
});g.linkProgram(p);return p},
U=(p,n)=>g.getUniformLocation(p,n),T=(p,v)=>g.texParameteri(3553,p,v),
X=(w,h,f)=>(g.bindTexture(3553,t=g.createTexture()),g.texImage2D(3553,0,f,w,h,0,6408,5126,null),T(10242,33071),T(10243,33071),T(10241,9729),g.bindFramebuffer(36160,F=g.createFramebuffer()),g.framebufferTexture2D(36160,36064,3553,t,0),F);
g.getExtension('EXT_color_buffer_float');
X(4096,Y,34836);g.viewport(0,0,4096,Y);g.useProgram(Q(MUSIC_SRC));g.drawArrays(4,0,3);
let d=new Float32Array(4096*Y*4);g.readPixels(0,0,4096,Y,6408,5126,d);
let u=new AudioBuffer({length:N,numberOfChannels:2,sampleRate:48e3}),a=u.getChannelData(0),b=u.getChannelData(1),
E=[1511,1931,2411,2971,3613,4289].map(n=>new Float32Array(n)),y=[0,0,0,0,0,0],c=[0,0,0,0,0,0],PL=new Float32Array(L),PR=new Float32Array(L);
for(;i<N;i++){let o=i*4,q=i%L,pl=PL[q],pr=PR[q],wl=d[o+2]+pr*.34,wr=d[o+3]+pl*.34,f=i>6624000?M.max(0,1-(i-6624000)/96000):1;
// Give the last call three seconds of silence before the reply.
if(i<4560000)f=M.min(1,M.max(0,(4416000-i)/17760));
PL[q]=wl*.58;PR[q]=wr*.58;s=0;
for(k=6;k--;)s+=y[k]=E[k][i%E[k].length];
for(k=6;k--;)E[k][i%E[k].length]=(k&1?wr:wl)*.28+(c[k]+=(y[k]-s/3-c[k])*.52)*.82;
a[i]=M.tanh((d[o]+(y[0]+y[2]+y[4])*.36+pl*.26)*f*f*.92);
b[i]=M.tanh((d[o+1]+(y[1]+y[3]+y[5])*.36+pr*.26)*f*f*.92)}
window.audio=u; //DEV
let x=C.cloneNode().getContext('2d');x.canvas.width=2048;x.canvas.height=1024;x.textAlign='center';x.fillStyle='#fff';
x.font='98px Georgia';x.letterSpacing='27px';x.fillText('THE LAST LIGHT',1024,546);
g.activeTexture(33985);g.bindTexture(3553,g.createTexture());g.texImage2D(3553,0,6408,6408,5121,x.canvas);g.generateMipmap(3553);T(10241,9987);T(10242,33071);T(10243,33071);
g.activeTexture(33984);let F1=X(W,H,34842);T(10241,9987);
let p1=Q(SCENE_SRC),p2=Q(POST_SRC),fr=q=>[F1,null].map((f,j)=>{let p=j?p2:p1;g.bindFramebuffer(36160,f);j&&g.generateMipmap(3553);g.viewport(0,0,W,H);g.useProgram(p);g.uniform1i(U(p,'B'),1);g.uniform4f(U(p,'R'),W,H,q,0);g.drawArrays(4,0,3)});
fr(0);
window.fr=fr;window.cv=C;window.gl=g;window.fbo=F1; //DEV
if(window.CAP)return; //DEV
let panel=P;
S.innerText='CLICK TO PLAY';
P.onclick=async function play(){z=0;P.onclick=0;let due=FRAME_PACER();let ac=new AudioContext(),sc=ac.createBufferSource(),lp=now=>{z||(sc.start(),z=ac.currentTime||1e-6);let q=ac.currentTime-z;if(due(now)||q>=140)fr(q);q<140?requestAnimationFrame(lp):(ac.close(),D.body.append(panel),panel.onclick=play)};
D.body.requestFullscreen().catch(_=>0);await ac.resume();panel.remove();sc.buffer=u;sc.connect(ac.destination);requestAnimationFrame(lp)}
})()
