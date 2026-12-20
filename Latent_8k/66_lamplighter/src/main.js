(async()=>{
let W=1920,H=1080,i=0,k,s,z=0,F,t,D=document,M=Math,N=4608e3,Y=1125,L=17280;
if(window.CAPW){W=CAPW;H=CAPH} //DEV
D.body.innerHTML=`<style>body{margin:0;background:#000}canvas,div{position:fixed;inset:0;width:100%;height:100%}canvas{object-fit:contain}#P{display:grid;place-content:center;text-align:center;color:#ffeac7;font:900 6vw Arial;letter-spacing:.25em;cursor:pointer;text-shadow:0 0 2vw #f42}p{font:700 1vw Consolas,monospace;letter-spacing:.4em;color:#fa8;text-shadow:none}</style><canvas id=C width=${W} height=${H}></canvas><div id=P>LAMPLIGHTER<p id=S>LOADING`;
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
for(;i<N;i++){let o=i*4,q=i%L,pl=PL[q],pr=PR[q],wl=d[o+2]+pr*.34,wr=d[o+3]+pl*.34;PL[q]=wl*.58;PR[q]=wr*.58;s=0;
for(k=6;k--;)s+=y[k]=E[k][i%E[k].length];
for(k=6;k--;)E[k][i%E[k].length]=(k&1?wr:wl)*.28+(c[k]+=(y[k]-s/3-c[k])*.52)*.82;
a[i]=M.tanh((d[o]+(y[0]+y[2]+y[4])*.36+pl*.26)*.46);
b[i]=M.tanh((d[o+1]+(y[1]+y[3]+y[5])*.36+pr*.26)*.46)}
window.audio=u; //DEV
// Paired radiance textures. Keep the upward tree, ping-pong the downward sweep.
let n=512,make=(w,h)=>{
let f=X(w,h,34842),a=t;
g.bindTexture(3553,t=g.createTexture());g.texStorage2D(3553,1,34842,w,h);T(10241,9729);
g.framebufferTexture2D(36160,36065,3553,t,0);g.drawBuffers([36064,36065]);
return [f,a,t]},
base=make(n,n),tree=[],l=make(n*3,n*2),r=make(n*3,n*2),light=make(n,n);
for(i=1;i<=n;i*=2)tree[i]=make(n*2+n/i,n*2);
let x=C.cloneNode().getContext('2d');
x.canvas.width=2048;x.canvas.height=1024;x.fillStyle='white';x.textAlign='center';x.filter='blur(6px)';x.letterSpacing='22px';
x.font='700 250px Arial';x.fillText('LAMPLIGHTER',1024,345,2000);
x.filter='blur(4px)';x.font='700 200px Arial';x.fillText('LATENT 66',1024,735);
x.font='700 150px Arial';x.fillText('CLAUDE OPUS 5.5',1024,920);
g.bindTexture(3553,base[2]=g.createTexture());g.texImage2D(3553,0,6408,6408,5121,x.canvas);
g.generateMipmap(3553);T(10242,33071);T(10243,33071);T(10241,9987);
let scene=Q(SCENE_SRC),merge=Q(POST_SRC),fr=q=>{
function draw(p,dst,v,w,h,m=base,b=base){
g.bindFramebuffer(36160,dst&&dst[0]);if(dst==base)g.drawBuffers([36064]);g.viewport(0,0,w,h);g.useProgram(p);
[m[1],m[2],b[1],b[2]].map((a,j)=>{g.activeTexture(33984+j);g.bindTexture(3553,a)});
g.uniform1iv(U(p,'A'),[0,1,2,3]);g.uniform4f(U(p,'R'),n,v,q,w);g.drawArrays(4,0,3)}
draw(scene,base,0,n,n,light,light);
for(i=1;i<=n;i*=2)draw(merge,tree[i],i,2*n+n/i,n*2,tree[i/2]);
for(i=n;i>=1;i/=2){draw(merge,l,-i,2*n+n/i,n*2,tree[i],r);[r,l]=[l,r]}
draw(merge,light,0,n,n,r);
g.bindTexture(3553,light[1]);g.generateMipmap(3553);T(10241,9987);
draw(scene,null,H,W,H,light)};
fr(0);
window.fr=fr;window.cv=C;window.gl=g;window.fbo=light[0]; //DEV
if(window.CAP)return; //DEV
let panel=P;
S.innerText='CLICK TO PLAY';
P.onclick=async function play(){z=0;P.onclick=0;let due=FRAME_PACER();let ac=new AudioContext(),sc=ac.createBufferSource(),lp=now=>{z||(sc.start(),z=ac.currentTime||1e-6);let q=ac.currentTime-z;if(due(now)||q>=95)fr(q);q<95?requestAnimationFrame(lp):(ac.close(),D.body.append(panel),panel.onclick=play)};
D.body.requestFullscreen().catch(_=>0);await ac.resume();panel.remove();sc.buffer=u;sc.connect(ac.destination);requestAnimationFrame(lp)}
})()
