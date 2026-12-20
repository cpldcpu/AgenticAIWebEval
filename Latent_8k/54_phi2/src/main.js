// Phi squared / Latent 54. Player and hall derived from Higher Still. Lines ending in //DEV are stripped from the release.
(async () => {
  let W = 1920, H = 1080, t, i = 0, k, s, l, r, z = 0, F;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  const D = document, M = Math, N = 8380800;
  D.title='PHI\u00b2  /  LATENT 54';
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100%;height:100%;object-fit:contain;background:#000;cursor:none></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:radial-gradient(ellipse at 50% 130%,#ab4b34,#190f1a 52%,#03030a);color:#ffd9b6;font:italic 10vw Georgia;cursor:pointer"><span id=mark>&#934;&#178;</span><p id=P2 style="font:1.04vw Arial;letter-spacing:.14em">CASTING`;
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
  X(4096, 2047, 34836);
  g.viewport(0, 0, 4096, 2047);
  const pm = Q(MUSIC_SRC);
  g.useProgram(pm);
  g.drawArrays(4, 0, 3);
  const d = new Float32Array(N * 4 + 4096 * 4);
  g.readPixels(0, 0, 4096, 2047, 6408, 5126, d);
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
  'LATENT,PHI\u00b2,ASTRA     /     54,FOR   ARTWORK     1996'.split(',').map((q, j) => {
    x.font = 'bold 77px Arial';
    x.letterSpacing = '28px';
    x.fillText(q, 1038, j * 128 + 96, 1980);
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
  // Two-pole reconstruction filter softens the sample-and-hold edges.
  let L1=0,L2=0,R1=0,R2=0;
  for (; i < N; i++) {
    s = 0;
    for (k = 8; k--;) s += y[k] = E[k][i % E[k].length];
    for (k = 8; k--;) E[k][i % E[k].length] = d[i * 4 + 2 + (k & 1)] * .25 + (c[k] += (y[k] - s / 4 - c[k]) * .6) * .898;
    l = d[i * 4] + y[0] + y[2] + y[4] + y[6];
    r = d[i * 4 + 1] + y[1] + y[3] + y[5] + y[7];
    L1+=.633*(l-L1);L2+=.633*(L1-L2);
    a[i] = M.tanh(L2 * .7);
    R1+=.633*(r-R1);R2+=.633*(R1-R2);
    b[i] = M.tanh(R2 * .7);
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
    let power=0;
    for(let n=0;n<1920;n+=12)power+=(a[(S*48000-n)|0]||0)**2;
    g.uniform4f(U(p,'R'),w,h,j?M.abs(S):S,M.sqrt(power/160));
    g.drawArrays(4,0,3);
  });
  // Benchmark the knotted filaments
  const test=()=>{
    const now=performance.now();
    fr(105);
    g.readPixels(0,0,1,1,6408,5121,new Uint8Array(4));
    return performance.now()-now;
  };
  test();
  window.fr = fr; window.cv = C; window.gl = g; window.fbo = F1; //DEV
  if (window.CAP) return; //DEV
  const cost=[test(),test(),test()].sort((a,b)=>a-b)[1];
  const levels=[360,540,720,900,1080,1440,2160];
  let index=levels.indexOf(+location.hash.slice(1));
  let auto=index<0;
  if(auto)index=cost<3.6?6:cost<7?5:cost<18?4:cost<26?3:cost<44?2:cost<83?1:0;
  let label='CLICK TO LAUNCH';
  const select=()=>{
    P2.innerText='LATENT 54   /   '+label+'   /   \u2190 '+levels[index]+'p \u2192';
  };
  const cover=P0;
  const reveal=()=>{
    fr(-36);
    mark.innerText='PHI\u00b2';
    cover.style.cssText+=';background:linear-gradient(90deg,#05030bfd,transparent 95%);place-content:center start;padding-left:9vw;font:bold 7vw Arial;text-align:left;letter-spacing:.07em'
  };
  reveal();select();
  onkeydown=e=>{
    if(cover.isConnected&&e.key.startsWith('Arrow')){
      auto=false;
      index=M.max(0,M.min(6,index+(e.key=='ArrowRight')-(e.key=='ArrowLeft')));
      select();
    }
  };
  onclick=function play(){
   onclick=0;
   let frames=0,stamp=0;
   function resize(height){
    if(height==H)return;
    H=height|0; W=H*16/9|0;
    C.width=M.max(1920,W);C.height=M.max(1080,H);

    g.texImage2D(3553,0,34842,W,H,0,6408,5126,null);
   }

    resize(levels[index]);
    cover.remove();
    C.requestFullscreen().catch(()=>{});
    const due = FRAME_PACER();
    const sc = new AudioContext().createBufferSource(), L = now => {
      z || (sc.start(), z = sc.context.currentTime || 1e-6);
      const S = sc.context.currentTime - z;

      if(due(now) || S>=174.6){
        // Measure 32 rendered frames, excluding skipped refreshes.
        if(auto&&index&&++frames==32){
          if(S-stamp>.88)resize(levels[--index]);
          stamp=S;frames=0;
        }
        fr(S);
      }
      if(S<174.6)requestAnimationFrame(L);
      else {
        if(D.fullscreenElement)D.exitFullscreen();
        sc.context.close();
        D.body.append(cover);
        label='CLICK TO REPLAY';reveal();select();
        z=0;
        onclick=play;
      }
    };
    sc.buffer = u;
    sc.connect(sc.context.destination);
    requestAnimationFrame(L);
  };
})();
