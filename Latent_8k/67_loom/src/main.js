(async()=>{
let W=1920,H=1080,i=0,k,s,z=0,F,t,D=document,M=Math,N=4320e3,Y=1055,L=33750,L2=50625;
if(window.CAPW){W=CAPW;H=CAPH} //DEV
D.body.innerHTML=`<style>body{margin:0;background:#0b1026}canvas,div{position:fixed;inset:0;width:100%;height:100%}#P{display:grid;place-content:center;text-align:center;color:#f3e6c8;font:900 6vw Georgia,serif;letter-spacing:.3em;cursor:pointer;text-shadow:0 0 2vw #c93}p{font:700 1vw Consolas,monospace;letter-spacing:.45em;color:#e0a52e;text-shadow:none}</style><canvas id=C width=${W} height=${H}></canvas><div id=P>LOOM<p id=S>LOADING`;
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
E=[1511,1931,2411,2971,3613,4289].map(n=>new Float32Array(n)),y=[0,0,0,0,0,0],c=[0,0,0,0,0,0],PL=new Float32Array(L),PR=new Float32Array(L),QL=new Float32Array(L2),QR=new Float32Array(L2);
for(;i<N;i++){let o=i*4,q=i%L,q2=i%L2,pl=PL[q],pr=PR[q],ql=QL[q2],qr=QR[q2],wl=d[o+2]+pr*.28+qr*.22,wr=d[o+3]+pl*.28+ql*.22,f=i>4176e3?M.max(0,1-(i-4176e3)/144e3):1;
PL[q]=wl*.6;PR[q]=wr*.6;QL[q2]=wl*.5;QR[q2]=wr*.5;s=0;
for(k=6;k--;)s+=y[k]=E[k][i%E[k].length];
for(k=6;k--;)E[k][i%E[k].length]=(k&1?wr:wl)*.3+(c[k]+=(y[k]-s/3-c[k])*.52)*.84;
a[i]=M.tanh((d[o]+(y[0]+y[2]+y[4])*.42+pl*.24+ql*.12)*f*f*.94);
b[i]=M.tanh((d[o+1]+(y[1]+y[3]+y[5])*.42+pr*.24+qr*.12)*f*f*.94)}
window.audio=u; //DEV
let x=C.cloneNode().getContext('2d');x.canvas.width=2048;x.canvas.height=512;x.textAlign='center';x.fillStyle='#fff';
'LOOM,LATENT 67,A CLOTH THAT LEARNS TO STAND,GLIMMER + CLINE + 2026'.split(',').map((q,j)=>{x.font=(j?'700 44px':'300 110px')+' Georgia,serif';x.letterSpacing=(j?18:60)+'px';x.fillText(q,1024,j*128+96)});
g.activeTexture(33985);g.bindTexture(3553,g.createTexture());g.texImage2D(3553,0,6408,6408,5121,x.canvas);g.generateMipmap(3553);T(10241,9987);T(10242,33071);T(10243,33071);
g.activeTexture(33984);let F1=X(W,H,34842);T(10241,9987);
let p1=Q(SCENE_SRC),p2=Q(POST_SRC),fr=q=>[F1,null].map((f,j)=>{let p=j?p2:p1;g.bindFramebuffer(36160,f);j&&g.generateMipmap(3553);g.viewport(0,0,W,H);g.useProgram(p);g.uniform1i(U(p,'B'),1);g.uniform4f(U(p,'R'),W,H,q,0);g.drawArrays(4,0,3)});
fr(0);
window.fr=fr;window.cv=C;window.gl=g;window.fbo=F1; //DEV
if(window.CAP)return; //DEV
let panel=P;
S.innerText='CLICK TO PLAY';
P.onclick=async function play(){panel.onclick=0;let due=FRAME_PACER();let ac=new AudioContext(),sc=ac.createBufferSource(),lp=now=>{z||(sc.start(),z=ac.currentTime||1e-6);let q=ac.currentTime-z;if(due(now)||q>=90.5)fr(Math.min(q,90));if(q<90.5)requestAnimationFrame(lp);else{ac.close();D.body.append(panel);panel.onclick=play}};
D.body.requestFullscreen().catch(_=>0);await ac.resume();panel.remove();sc.buffer=u;sc.connect(ac.destination);requestAnimationFrame(lp)}
})();
