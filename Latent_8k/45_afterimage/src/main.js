(async () => {
  let W = 1920, H = 1080, t, z = 0, i = 0, k, s, l, r, e = 0;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  const D = document;
  D.title='AFTERIMAGE / Astra + Latent / 8K';
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100vw;height:100vh;object-fit:contain;background:#000;cursor:none></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:repeating-linear-gradient(#0003 0 1px,transparent 1px 3px),radial-gradient(#073032,#010508 65%);color:#afffdf;text-shadow:0 0 .4em #1fb;font:italic 900 10vw Arial;cursor:pointer;user-select:none">AFTERIMAGE<div id=P2 style="font:bold 1.5vw Arial;letter-spacing:.16em;color:#83cab6;border-top:1px solid #397467;padding:1em;text-shadow:none"></div></div>`;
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

  // title and captions -> texture unit 1, four centered lines
  const x = D.createElement('canvas').getContext('2d');
  x.canvas.width = 2048;
  x.canvas.height = 1024;
  x.fillStyle = '#fff';
  ['AFTERIMAGE','L A T E N T','ASTRA    /    45','NO SIGNAL'].map((s,i)=>{
    x.font='italic 900 234px Arial Black,Arial';
    x.textAlign='center';
    x.fillText(s,1024,i*256+213,2020);
  });  g.activeTexture(33985);
  g.bindTexture(3553, g.createTexture());
  g.texImage2D(3553, 0, 6408, 6408, 5121, x.canvas);
  g.generateMipmap(3553);
  g.texParameteri(3553, 10241, 9987);
  g.activeTexture(33984);

  // music: one pixel per sample, rendered by the GPU; xy dry, zw the send to the hall
  X(4096, 1407, 34836);
  g.viewport(0, 0, 4096, 1407);
  g.useProgram(Q(MUSIC_SRC));
  g.drawArrays(4, 0, 3);
  const d = new Float32Array(23052288);
  g.readPixels(0, 0, 4096, 1407, 6408, 5126, d);
  g.deleteTexture(t);
  // the hall: four damped delay lines mixed by a Householder matrix; then a slow compressor that cannot clip
  const u = new AudioBuffer({ length: 5760e3, numberOfChannels: 2, sampleRate: 48e3 }), a = u.getChannelData(0), b = u.getChannelData(1),
    E = [2203, 2917, 3571, 4409].map(n => new Float32Array(n)), y = [0, 0, 0, 0], c = [0, 0, 0, 0];
  for (; i < 5760e3; i++) {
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
  await Y('ASTRA / LATENT / 45');
  const buffers=[0,1].map(()=>{
    const F=X(W,H,34842);
    g.texParameteri(3553,10242,33071);
    g.texParameteri(3553,10243,33071);
    g.texParameteri(3553,10241,9987);
    g.generateMipmap(3553);
    return [F,t];
  }),p1=Q(SCENE_SRC),p2=Q(POST_SRC),
  dots=Q(`#version 300 es
precision highp float;in vec3 K;out vec4 O;void main(){O=vec4(K*max(0.,1.-length(gl_PointCoord*2.-1.)),1);}`,`#version 300 es
uniform vec4 R;out vec3 K;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
 float t=R.z,b=t/.375,u=float(gl_VertexID%512)/512.*6.283185,v=float(gl_VertexID/512)/128.*6.283185,h=fract(sin(float(gl_VertexID))*4732.),a=t*.71;
 float r=1.+.38*cos(3.*u+v+a);
 vec3 d=vec3(r*cos(2.*u),r*sin(2.*u),.56*sin(3.*u+v+a));
 vec3 m=vec3(cos(u)*sin(v),sin(u)*sin(v),cos(v));
 m*=1.+.32*cos(7.*u+t)*sin(6.*v+t);
 d=mix(d,m,smoothstep(-.4,.6,sin(t*.83)));
 d.xz=rot(a)*d.xz;d.yz=rot(a*.63)*d.yz;
 float wing=smoothstep(34.,37.,t)*(1.-smoothstep(45.8,48.,t));
 if(t>=84.)wing=.5+.5*cos(t);
 float side=u<3.14159?1.:-1.,i=fract(u*.31831),j=v*.159155;
 float f=sin(t*4.18879+.44*cos(t*2.0944));
 float angle=i*2.54-1.42;
 float span=(.92+.64*exp(-pow(abs(angle-.49)*2.12,2.))-.37*exp(-pow(abs(angle+.13)*8.,2.))+.043*cos(34.*angle));
 float radius=span*sqrt(j);
 vec2 w=vec2(cos(angle),sin(angle))*radius;
 float flap=.42+.59*f+.16*sin(5.*radius-6.*t);
 vec3 butterfly=vec3(side*w.x*cos(flap),w.y+.08,w.x*sin(flap));
 if(i<.039){
   float b1=i*161.;
   butterfly=vec3(.055*cos(b1)*sin(j*3.14),.75*j-.45,.05*sin(b1));
   if(i<.006)butterfly=vec3(side*(.17*j*j+.024*sin(j*6.)),.24+j*.37,.1*j);
 }
 butterfly.yz=rot(.29*sin(t*1.6))*butterfly.yz;
 butterfly.xy=rot(.29*sin(t*1.13))*butterfly.xy;
 butterfly+=vec3(.29*cos(t),.065*sin(t*2.3)-.045,-.41);
 d=mix(d,butterfly,wing);
 float x=exp(-max(0.,t-24.)*2.);
 // Wake the rows of monitors and pull the picture into orbit
 vec3 seed=vec3((floor(j*6.)-2.5)*.81+.37*(i-.5),-.68+.35*sin(8.*u),.0);
 float pop=smoothstep(23.13,24.07,t+.23*h);
 d=mix(seed,d,pop);
 d+=pop*x*vec3(cos(u+v),sin(u+v),sin(v*3.)*.63)*(1.7+h);
 d*=1.+.09*exp(-fract(b)*5.);
 float z=2.1/max(1.,3.5+d.z);
 vec2 p=d.xy*z*vec2(R.y/R.x,1.);
 if(t>=84.)p=p*.5+vec2(.5,-.5);
 gl_Position=vec4(p,0,1);
 gl_PointSize=(2.+5.*h*h)*z*R.y/720.*(t>=84.?.58:1.);
 float rim=abs(length((w-vec2(.91,.42))*vec2(.73,1.))-.18);
 float veins=.13+.87*step(.91,cos(angle*41.+.93*sin(4.*radius)))+.77*step(.92,cos(j*28.));
 vec3 pigment=(.51+.49*cos(vec3(.8,2.2,4.2)+j*5.+sin(t)+i*2.))*veins;
 if(rim<.043||i<.039||j>.96)pigment=vec3(.93,.62,.18);
 else if(rim<.12)pigment*=.035;
 K=(.54+.48*cos(vec3(0,2,4)+a+v+sin(u*3.)))*(.17+h*h)*smoothstep(23.,24.,t);
 // A few points detach from the scalloped trailing edge
 if(wing>.0&&j>.94&&h>.73){
  float age=fract(h*18.+t*.67);
  gl_Position.xy+=age*wing*vec2(side*(.21+.18*sin(12.*u)),.52*sin(v*13.+u)-.35);
  gl_PointSize*=1.33;
  pigment=vec3(.21,.76,1.)*pow(1.-age,2.)*3.;
 }
 if(t<25.)K=mix(K,vec3(.09,.85,1)*.43,x);
 if(t<24.)K*=smoothstep(23.,23.75,t);
 K=mix(K,pigment*(.34+h),wing)*(t<84.?clamp(R.w*19.,.17,.54):1.);
}
`);
  let last=-1,F;
  g.viewport(0,0,W,H);
  g.blendFunc(1,1);
  const fr=T=>{
    if(window.CAP && T>0 && (T-last>.25 || T<last)) {last=T-1;for(let j=30;j>0;j--){if(j<30)last=T-j/60-1/60;else last=T-j/60;fr(T-j/60)}} //DEV
    const use=P=>{
      g.useProgram(P);
      g.uniform4f(g.getUniformLocation(P,'R'),W,H,T,T-last);
      g.uniform1i(g.getUniformLocation(P,'B'),1);
    };
    buffers.reverse();
    F=buffers[0][0];
    g.bindFramebuffer(36160,F);
    g.bindTexture(3553,buffers[1][1]);
    use(p1);
    g.drawArrays(4,0,3);
    if(T>=23&&T<48||T>=84&&T<108){
      use(dots);g.enable(3042);g.drawArrays(0,0,65536);g.disable(3042);
    }
    g.bindFramebuffer(36160,null);
    g.bindTexture(3553,buffers[0][1]);
    g.generateMipmap(3553);
    use(p2);
    g.drawArrays(4,0,3);
    last=T;
  };
  fr(0);
  g.readPixels(0, 0, 1, 1, 6408, 5121, new Uint8Array(4));
  window.fr = fr; window.cv = C; window.gl = g; window.fbo = F; //DEV
  if (window.CAP) return; //DEV
  P2.innerText='LATENT  /  8K    +    CLICK TO TUNE IN';
  onclick = function play(e) {
    onclick = 0;
    const cover=P0;
    cover.remove();
    C.requestFullscreen();
    const s = new AudioContext().createBufferSource(), L = q => {
      z || (s.start(), z = s.context.currentTime || 1e-6);
      fr(s.context.currentTime-z);
      if(s.context.currentTime-z<121) requestAnimationFrame(L);
      else {if(D.fullscreenElement)D.exitFullscreen();D.body.append(cover);onclick=play;z=0;s.context.close();P2.innerText='CLICK TO REPLAY'}
    };
    s.buffer = u;
    s.connect(s.context.destination);
    requestAnimationFrame(L);
  };
})();


