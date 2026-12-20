// HIGHER STILL - Latent 51. Loader and FDN adapted from Aureole. Lines ending in //DEV are stripped from the release.
(async () => {
  let W = 1920, H = 1080, t, i = 0, k, s, l, r, z = 0, F;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  const D = document, M = Math, N = 5760000, SM = 4096;
  D.title='HIGHER STILL / LATENT 51';
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100%;height:100%;object-fit:contain;background:#000;cursor:none></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:linear-gradient(#030818,#183047 66%,#e59671);color:#fff;font:200 4vw Georgia;letter-spacing:.4em;cursor:pointer">HIGHER STILL<p id=P2 style=font-size:1vw;letter-spacing:.3em>sculpting the divide`;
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
    g.texImage2D(3553, 0, f, w, h, 0, f==33325?6403:6408, 5126, null);
    T(10242, 33071);
    T(10243, 33071);
    T(10241, 9729);
    g.bindFramebuffer(36160, F = g.createFramebuffer());
    g.framebufferTexture2D(36160, 36064, 3553, t, 0);
    return F;
  };

  // soundtrack: one pixel per stereo sample
  X(4096, 1407, 34836);
  g.viewport(0, 0, 4096, 1407);
  const pm = Q(MUSIC_SRC);
  g.useProgram(pm);
  g.drawArrays(4, 0, 3);
  const d = new Float32Array(N * 4 + 4096 * 4);
  g.readPixels(0, 0, 4096, 1407, 6408, 5126, d);
  g.deleteTexture(t);

  // tiling 3D noise, baked layer by layer by the same program
  g.activeTexture(33986);
  g.bindTexture(32879, t = g.createTexture());
  g.texImage3D(32879, 0, 32856, 128, 128, 128, 0, 6408, 5121, null);
  g.viewport(0, 0, 128, 128);
  for (k = 128; k--;) {
    g.framebufferTextureLayer(36160, 36064, t, 0, k);
    g.uniform4f(U(pm, 'R'), k, 1, 0, 0);
    g.drawArrays(4, 0, 3);
  }
  g.generateMipmap(32879);
  g.texParameteri(32879, 10241, 9987);

  // text
  const x = C.cloneNode().getContext('2d');
  x.canvas.width = 2048;
  x.canvas.height = 512;
  x.textAlign = 'center';
  x.fillStyle = '#fff';
  'HIGHER STILL,LATENT  /  51,ASTRA  (GPT-6.3),A LATENT 8K'.split(',').map((q, j) => {
    x.font = `200 ${j ? 56 : 110}px Georgia`;
    x.letterSpacing = j > 2 ? '8px' : '40px';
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

  g.activeTexture(33987);
  X(SM,SM,33325);
  g.viewport(0,0,SM,SM);
  g.uniform4f(U(pm,'R'),0,2,0,0);
  g.drawArrays(4,0,3);
  g.generateMipmap(3553);
  T(10241,9987);
  g.activeTexture(33988);
  let side=1024, F0=X(side,side,33325);
  g.activeTexture(33984);
  const F1=X(W,H,34842),p1=Q(SCENE_SRC),p2=Q(POST_SRC);
  T(10241,9987);
  g.viewport(0,0,W,H);
  const fr=S=>[p1,p1,p2].map((p,j)=>{
    g.bindFramebuffer(36160,[F0,F1,null][j]);
    const w=j==2?C.width:j?W:side,h=j==2?C.height:j?H:side;
    g.viewport(0,0,w,h);
    j==2 && g.generateMipmap(3553);
    g.useProgram(p);
    g.uniform1i(U(p,'A'),j==2?0:2);
    g.uniform1i(U(p,'B'),j==2?1:3);
    if(j<2)g.uniform1i(U(p,'B[1]'),j?4:1);
    g.uniform4f(U(p,'R'),w,h,S,j);
    g.drawArrays(4,0,3);
  });
  // Warm up, then time a sunlit cloud frame. Ignore stalls while clocks ramp up.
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
  if(index<0)index=cost<18?4:cost<26?3:cost<44?2:cost<83?1:0;
  let label='CLICK TO ASCEND';
  const select=()=>{
    P2.innerText='LATENT 51   /   '+label+'   /   ← '+levels[index]+'p →';
  };
  select();
  onkeydown=e=>{
    if(cover.isConnected){
      index=M.max(0,M.min(5,index+(e.key=='ArrowRight')-(e.key=='ArrowLeft')));
      select();
    }
  };
  const cover=P0;
  onclick=function play(){
   onclick=0;
   const height=levels[index];
   if(height!=H){
    // Keep the 4096 terrain. Titles always run at 1080p or higher.
    H=height|0; W=H*16/9|0;
    C.width=M.max(1920,W);C.height=M.max(1080,H);
    side=M.min(H,1024);
    g.activeTexture(33988);
    g.texImage2D(3553,0,33325,side,side,0,6403,5126,null);
    g.activeTexture(33984);
    g.texImage2D(3553,0,34842,W,H,0,6408,5126,null);
  }

    cover.remove();
    C.requestFullscreen().catch(()=>{});
    const due = FRAME_PACER();
    const sc = new AudioContext().createBufferSource(), L = now => {
      z || (sc.start(), z = sc.context.currentTime || 1e-6);
      const S = sc.context.currentTime - z;
      if(due(now) || S>=120)fr(S);
      if(S<120)requestAnimationFrame(L);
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
