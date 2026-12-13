(async () => {
  let W = 1920, H = 1080, t, z = 0, i = 0, k, s, l, r, e = 0;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  const D = document;
  D.title='ROOM FOR TWO / Astra + Latent / 8K';
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100vw;height:100vh;object-fit:contain;background:#000;cursor:none></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:radial-gradient(ellipse at 50% 140%,#773348,#0b2132 45%,#050917);color:#fff4d8;text-shadow:.05em .05em #fa6047;font:900 8vw Arial Black,Arial;cursor:pointer;user-select:none">ROOM FOR TWO<div id=P2 style="font:bold 1.5vw Arial;letter-spacing:.16em;color:#6bfffd;margin-top:1em;font-family:Consolas;text-shadow:none"></div></div>`;
  // show a status line and let the browser paint it before the next blocking step
  const Y = s => (P2.innerText = s, new Promise(r => requestAnimationFrame(_ => setTimeout(r, 60))));
  await Y('LATENT / 8K');
  const g = C.getContext('webgl2');
  g.getExtension('EXT_color_buffer_float');

  // program from fragment source; fullscreen triangle from gl_VertexID
  const Q = (f,V) => {
    const p = g.createProgram();
    const t0 = performance.now(); //DEV
    [V||'#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}', f].map((s, i) => {
      const h = g.createShader(35633 - i);
      g.shaderSource(h, s);
      g.compileShader(h);
      g.attachShader(p, h);
      if (!g.getShaderParameter(h, 35713)) console.error('SHADER ' + i + ': ' + g.getShaderInfoLog(h)); //DEV
    });
    g.linkProgram(p);
    g.getProgramParameter(p, 35714); // block here until it is compiled, not in the first frame
    console.log('compile ' + f.length + ' bytes: ' + (performance.now() - t0 | 0) + ' ms'); //DEV
    return p;
  };
  // float texture + framebuffer
  const X = (w, h, f) => {
    g.bindTexture(3553, t = g.createTexture());
    g.texImage2D(3553, 0, f, w, h, 0, 6408, 5126, null);
    const F = g.createFramebuffer();
    g.bindFramebuffer(36160, F);
    g.framebufferTexture2D(36160, 36064, 3553, t, 0);
    return F;
  };

  // Reconstruct the local HTML, including the escaped comment and loader.
  const picture=SCENE_SRC;
  const source=
    window.release|| //DEV
    (window.s?Array.from('<meta charset=l9><!--'+window.s+'-->'+D.scripts[0].outerHTML,c=>window.t.indexOf(c)):Array.from({length:8192},(_,i)=>(i*i+picture.charCodeAt(i%picture.length))%251));

  let bytes=source.length;
  // title, story and a row of packed file data -> unit 1
  const x = D.createElement('canvas').getContext('2d');
  x.canvas.width = 2048;
  x.canvas.height = 4096;
  x.fillStyle = '#fff';
  ['02 / CLAWD > can Pip fit in 8K?', 'ROOM FOR TWO', 'out of space.', 'delete the world?', 'yes.', 'we fit, Clawd.',window.s||window.release?bytes+' / 8192 BYTES':'TWO IN 8K','ASTRA + PIP   /   LATENT'].map((s,i)=>{
    x.font=i==1?'900 218px Arial Black,Arial':'bold 174px Consolas,monospace';
    x.textAlign='center';
    x.fillText(s,1024,i*256+213,2020);
  });
  // Print the very fragment program used to draw these sets.
  x.font='bold 30px Consolas,monospace';
  x.textAlign='left';

  for(let row=0;row<64;row++)x.fillText(picture.slice(row*108,row*108+108),0,2074+row*32);
  const image=x.createImageData(2048,4);
  source.slice(0,8192).forEach((v,i)=>{image.data[i*4]=v;image.data[i*4+3]=255});
  x.putImageData(image,0,0);
  g.activeTexture(33985);
  g.bindTexture(3553, g.createTexture());
  g.texImage2D(3553, 0, 6408, 6408, 5121, x.canvas);
  g.generateMipmap(3553);
  g.texParameteri(3553, 10241, 9987);
  g.activeTexture(33984);

  // music: one pixel per sample, rendered by the GPU; xy dry, zw the send to the hall
  X(4096, 1350, 34836);
  g.viewport(0, 0, 4096, 1350);
  const music=Q(MUSIC_SRC);
  g.useProgram(music);
  g.uniform1i(g.getUniformLocation(music,'B'),1);
  g.drawArrays(4, 0, 3);
  const d = new Float32Array(22118400);
  g.readPixels(0, 0, 4096, 1350, 6408, 5126, d);
  g.deleteTexture(t);
  // the hall: four damped delay lines mixed by a Householder matrix; then a slow compressor that cannot clip
  const u = new AudioBuffer({ length: 5529600, numberOfChannels: 2, sampleRate: 48e3 }), a = u.getChannelData(0), b = u.getChannelData(1),
    E = [2203, 2917, 3571, 4409].map(n => new Float32Array(n)), y = [0, 0, 0, 0], c = [0, 0, 0, 0];
  for (; i < 5529600; i++) {
    s = 0;
    for (k = 4; k--;) s += y[k] = E[k][i % E[k].length];
    for (k = 4; k--;) E[k][i % E[k].length] = d[i * 4 + 2 + (k & 1)] * .2 + (c[k] += (y[k] - s / 2 - c[k]) * .45) * .88;
    l = d[i * 4] + y[0] + y[2] * .5;
    r = d[i * 4 + 1] + y[1] + y[3] * .5;
    e = Math.max(Math.abs(l), Math.abs(r), e * .99997);
    a[i] = l / (.4 + e);
    b[i] = r / (.4 + e);
  }
  window.audio = u; //DEV

  // visuals
  await Y('ASTRA / LATENT / 47');
  const F = X(W, H, 34842), p1 = Q(picture), p2 = Q(POST_SRC),
  stars=Q(`#version 300 es
precision highp float;in vec3 K;out vec4 O;void main(){O=vec4(K*max(0.,1.-length(gl_PointCoord*2.-1.)),0);}`,`#version 300 es
uniform vec4 R;uniform sampler2D B;out vec3 K;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
 int i=gl_VertexID;
 float t=R.z,s=floor(t/12.8),u=fract(t/12.8),n=float(i);
 float value=texelFetch(B,ivec2(i%2048,i/2048),0).r;
 float a=n*2.399963,f=n/R.w,g=fract(n*.754877);
 vec2 p=vec2(cos(a),sin(a));
 float z=1.,size=1.;
 if(s==3.){
  float m=6.283185*float(i/128)/64.;
  float j=6.283185*float(i%128)/128.;
  vec3 d=vec3(cos(m),sin(m),0)*(1.04+.26*cos(j)+.12*value);
  d.z=.29*sin(j);
  d.xy*=1.+.23*cos(m*5.+t*3.)*sin(t);
  d.xy=rot(t)*d.xy;
  d.xz=rot(t*.73)*d.xz;
  d.yz=rot(t*.53)*d.yz;
  z=2.73/(3.22+d.z);
  p=d.xy*z;
  // Lay out all 8192 slots, then roll the page into a torus
  vec2 page=(vec2(i%128,i/128)-vec2(63.5,31.5))*.024;
  page.y=-page.y;
  float roll=smoothstep(.04,.44,u-.073*g);
  p=mix(page,p,roll);
  z=mix(1.,z,roll);
  size=mix(4.6,3.1,roll);
 }else if(s==6.||s==4.){
  float m=f*38.+t*1.6;
  vec3 d=vec3(cos(m),sin(m),0)*(1.69+.38*cos(a)+value*.074);
  d.z=(f-.5)*5.+.46*sin(a);
  d.xz=rot(t)*d.xz;
  d.yz=rot(t*.3)*d.yz;
  z=2.6/(3.9+d.z);
  p=d.xy*z;
  size=s==6.?3.7:2.9;
  if(s==4.)p=mix(p,vec2(.45,.0)+(value+.2)*.49*p,smoothstep(.15,.55,u));
 }else{
  p*=sqrt(f)*2.1;
  p+=.049*vec2(cos(n*.55),sin(n*3.6));
  p=rot(.073*t)*p;
  p.y*=.71;
  float x=sin(a);
  vec2 heart=vec2(x*x*x,(13.*cos(a)-5.*cos(2.*a)-2.*cos(3.*a)-cos(4.*a))/16.);
  float k=smoothstep(101.,106.,t)*(1.-smoothstep(110.,114.,t));
  if(value>.54){
   float age=max(0.,t-110.);
   vec2 origin=vec2(0,.442)+heart*(.395+.124*g+.014*sin(t*7.85));
   vec2 burst=vec2(cos(n*.17),sin(n*.17))*(value-.51)*age;
   p=mix(p,origin,k)+burst+vec2(0,-.093*age*age);
  }
  size=2.29+.66*k*step(.54,value);
 }
 gl_Position=vec4(p*vec2(.5625,1),0,1);
 gl_PointSize=(2.36+2.55*value)*z*size*R.y/1080.;
 K=mix(vec3(.016,.73,1),vec3(1,.26,.044),step(.54,value))*(.75+value*value)*(.78+.22*sin(t*4.+n));
 if(s>=7.&&value>.54)K=vec3(1,.055,.12)*value;
 if(s==8.&&value<.54&&g>.95){K*=2.;gl_PointSize*=1.6;}
 if(s==3.)K*=.82+.18*cos(t*5.+n*.049);
 if(s==4.)K*=1.-smoothstep(.71,.95,u);
}
`);
  g.blendFunc(772,1);
  g.texParameteri(3553, 10242, 33071);
  g.texParameteri(3553, 10243, 33071);
  g.texParameteri(3553, 10241, 9987); // trilinear, so the blur from the coarse mip levels is smooth
  g.viewport(0, 0, W, H);
  const fr = T => {
    g.bindFramebuffer(36160, F);
    g.useProgram(p1);
    g.uniform1i(g.getUniformLocation(p1,'B'),1);
    g.uniform4f(g.getUniformLocation(p1, 'R'), W, H, T, bytes);
    g.drawArrays(4, 0, 3);
    if(T>=38.4&&T<64||T>=76.8){
      g.enable(3042);
      g.useProgram(stars);
      g.uniform1i(g.getUniformLocation(stars,'B'),1);
      g.uniform4f(g.getUniformLocation(stars,'R'),W,H,T,bytes);
      g.drawArrays(0,0,bytes);
      g.disable(3042);
    }
    g.bindFramebuffer(36160, null);
    g.generateMipmap(3553);
    g.useProgram(p2);
    g.uniform4f(g.getUniformLocation(p2, 'R'), W, H, T, bytes);
    g.uniform1i(g.getUniformLocation(p2, 'B'), 1);
    g.drawArrays(4, 0, 3);
  };
  fr(0);
  g.readPixels(0, 0, 1, 1, 6408, 5121, new Uint8Array(4));
  window.fr = fr; window.cv = C; window.gl = g; window.fbo = F; //DEV
  if (window.CAP) return; //DEV
  P2.innerText='> LATENT 47   /   CLICK TO START';
  onclick = function play(e) {
    onclick = 0;
    const cover=P0;
    cover.remove();
    C.requestFullscreen();
    const s = new AudioContext().createBufferSource(), L = q => {
      z || (s.start(), z = s.context.currentTime || 1e-6);
      fr(s.context.currentTime-z);
      if(s.context.currentTime-z<116) requestAnimationFrame(L);
      else {if(D.fullscreenElement)D.exitFullscreen();D.body.append(cover);onclick=play;z=0;s.context.close();P2.innerText='CLICK TO REWIND'}
    };
    s.buffer = u;
    s.connect(s.context.destination);
    requestAnimationFrame(L);
  };
})();
