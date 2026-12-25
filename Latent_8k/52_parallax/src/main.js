// PARALLAX - Latent 52. Loader and FDN adapted from Higher Still. Lines ending in //DEV are stripped from the release.
(async () => {
  let W = 1920, H = 1080, t, i = 0, k, s, l, r, z = 0, F;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  const D = document, M = Math, N = 8861538;
  D.title='PARALLAX / LATENT 52';
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100%;height:100%;object-fit:contain;background:#000;cursor:none></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:linear-gradient(#000,#071117 67%,#267481 68%,#000 68.2%);color:#fff;font:200 4vw Arial;letter-spacing:.4em;cursor:pointer">PARALLAX<p id=P2 style=font-size:1vw;letter-spacing:.3em>integrating orbits`;
  await new Promise(setTimeout);
  const g = C.getContext('webgl2');
  g.getExtension('EXT_color_buffer_float');
  const Q = f => {
    const p = g.createProgram();
    const t0 = performance.now(); //DEV
    ['#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}', f].map((c, j) => {
      const h = g.createShader(35633 - j);
      g.shaderSource(h, c);
      g.compileShader(h);
      g.attachShader(p, h);
      if (!g.getShaderParameter(h, 35713)) console.error('SHADER ' + j + ': ' + g.getShaderInfoLog(h)); //DEV
    });
    g.linkProgram(p);
    g.getProgramParameter(p, 35714); //DEV
    console.log('compile ' + f.length + ' bytes: ' + (performance.now() - t0 | 0) + ' ms'); //DEV
    return p;
  };
  const U = (p, n) => g.getUniformLocation(p, n);
  const T = (p, v) => g.texParameteri(3553, p, v);
  // float texture with a framebuffer on the active unit
  const X = (w, h, f) => {
    g.bindTexture(3553, t = g.createTexture());
    g.texImage2D(3553, 0, f, w, h, 0, 6408, 5126, null);
    T(10242, 33071);
    T(10243, 33071);
    T(10241, 9729);
    g.bindFramebuffer(36160, F = g.createFramebuffer());
    g.framebufferTexture2D(36160, 36064, 3553, t, 0);
    return F;
  };

  // soundtrack: one pixel per stereo sample
  X(4096, 2164, 34836);
  g.viewport(0, 0, 4096, 2164);
  const pm = Q(MUSIC_SRC);
  g.useProgram(pm);
  g.drawArrays(4, 0, 3);
  const d = new Float32Array(N * 4 + 4096 * 4);
  g.readPixels(0, 0, 4096, 2164, 6408, 5126, d);
  g.deleteTexture(t);

  // Random RGBA lattice for filtered 3D noise
  g.activeTexture(33986);
  g.bindTexture(32879, g.createTexture());
  let seed=1;
  g.texImage3D(32879,0,32856,128,128,128,0,6408,5121,new Uint8Array(8388608).map(()=> (seed=seed*1664525+1013904223>>>0)>>>24));
  g.texParameteri(32879,10241,9729);
  
  // text
  const x = C.cloneNode().getContext('2d');
  x.canvas.width = 2048;
  x.canvas.height = 512;
  x.textAlign = 'center';
  x.fillStyle = '#fff';
  'L A T E N T,PARALLAX,THE FIFTH PLANET,ASTRA   /   LATENT   52'.split(',').map((q, j) => {
    x.font = 'bold 78px Arial';
    x.letterSpacing = '72px';
    x.fillText(q, 1044, j * 128 + 96, 1980);
  });
  g.activeTexture(33985);
  g.bindTexture(3553, g.createTexture());
  g.texImage2D(3553, 0, 6408, 6408, 5121, x.canvas);
  g.generateMipmap(3553);
  T(10241, 9987);

  // audio: hall reverb (feedback delay network) and a soft limiter
  const u = new AudioBuffer({ length: N, numberOfChannels: 2, sampleRate: 48e3 }),
    a = u.getChannelData(0), b = u.getChannelData(1);
  const E = [1447, 1811, 2311, 2861, 3463, 4099, 4817, 5417].map(n => new Float32Array(n)),
    y = [0, 0, 0, 0, 0, 0, 0, 0], c = [0, 0, 0, 0, 0, 0, 0, 0];
  for (; i < N; i++) {
    s = 0;
    for (k = 8; k--;) s += y[k] = E[k][i % E[k].length];
    for (k = 8; k--;) E[k][i % E[k].length] = d[i * 4 + 2 + (k & 1)] * .25 + (c[k] += (y[k] - s / 4 - c[k]) * .6) * .927;
    l = d[i * 4] + y[0] + y[2] + y[4] + y[6];
    r = d[i * 4 + 1] + y[1] + y[3] + y[5] + y[7];
    a[i] = M.tanh(l * .8);
    b[i] = M.tanh(r * .8);
  }
  window.audio = u; //DEV

  g.activeTexture(33984);
  const F1=X(W,H,34842),p1=Q(SCENE_SRC),p2=Q(POST_SRC);
  T(10241,9987);
  const fr=S=>[p1,p2].map((p,j)=>{
    g.bindFramebuffer(36160,j?null:F1);
    const w=j?C.width:W,h=j?C.height:H;
    g.viewport(0,0,w,h);
    if(j)g.generateMipmap(3553);
    g.useProgram(p);
    g.uniform1i(U(p,'A'),j?0:2);
    g.uniform1i(U(p,'B'),1);
    g.uniform4f(U(p,'R'),w,h,S,j);
    g.drawArrays(4,0,3);
  });
  // Time a spiral arm crossing
  const test=()=>{
    const now=performance.now();
    fr(56);
    g.readPixels(0,0,1,1,6408,5121,new Uint8Array(4));
    return performance.now()-now;
  };
  test();
  window.fr = fr; window.cv = C; window.gl = g; window.fbo = F1; //DEV
  if (window.CAP) return; //DEV
  const cost=M.min(test(),test(),test());
  const levels=[360,540,720,900,1080,1440];
  let index=levels.indexOf(+location.hash.slice(1));
  let auto=index<0;
  if(auto)index=cost<18?4:cost<26?3:cost<44?2:cost<83?1:0;
  let label='CLICK TO LAUNCH';
  const select=()=>{
    P2.innerText='LATENT 52   /   '+label+'   /   \u2190 '+levels[index]+'p \u2192';
  };
  select();
  onkeydown=e=>{
    if(cover.isConnected&&e.key.startsWith('Arrow')){
      auto=false;
      index=M.max(0,M.min(5,index+(e.key=='ArrowRight')-(e.key=='ArrowLeft')));
      select();
    }
  };
  const cover=P0;
  onclick=function play(){
   onclick=0;
   const height=levels[index];
   function resize(height){
    if(height==H)return;
    H=height|0; W=H*16/9|0;
    C.width=M.max(1920,W);C.height=M.max(1080,H);

    g.texImage2D(3553,0,34842,W,H,0,6408,5126,null);
   }

    resize(height);
    cover.remove();
    C.requestFullscreen().catch(()=>{});
    const sc = new AudioContext().createBufferSource(), L = _ => {
      z || (sc.start(), z = sc.context.currentTime || 1e-6);
      const S = sc.context.currentTime - z;
      if(auto&&S>=960/13)resize(M.min(1080,height*2));
      fr(S);
      if(S<184.616)requestAnimationFrame(L);
      else {
        if(D.fullscreenElement)D.exitFullscreen();
        sc.context.close();
        D.body.append(cover);
        label='CLICK TO REPLAY';select();
        z=0;
        onclick=play;
      }
    };
    sc.buffer = u;
    sc.connect(sc.context.destination);
    requestAnimationFrame(L);
  };
})();