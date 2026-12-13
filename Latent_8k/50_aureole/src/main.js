// AUREOLE - Latent 50 (Claude Fable 5.2 in Claude Code). Lines ending in //DEV are stripped from the release.
(async () => {
  let W = 2560, H = 1440, t, i = 0, k, s, l, r, z = 0, F;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  const D = document, M = Math, N = 48e5, SM = 2048;
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100%;height:100%;object-fit:contain;background:#000;cursor:none></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:linear-gradient(#124,#fb7);color:#fff;font:200 6vw Segoe UI;letter-spacing:.4em;cursor:pointer">AUREOLE<p id=P2 style=font-size:1vw>gathering clouds`;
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
  X(4096, 1172, 34836);
  g.viewport(0, 0, 4096, 1172);
  const pm = Q(MUSIC_SRC);
  g.useProgram(pm);
  g.drawArrays(4, 0, 3);
  const d = new Float32Array(N * 4 + 4096 * 4);
  g.readPixels(0, 0, 4096, 1172, 6408, 5126, d);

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
  'AUREOLE,LATENT  50,CLAUDE  FABLE  5.2,learned from everyone who ever looked up'.split(',').map((q, j) => {
    x.font = `200 ${j ? 56 : 110}px Segoe UI`;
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
    for (k = 8; k--;) E[k][i % E[k].length] = d[i * 4 + 2 + (k & 1)] * .25 + (c[k] += (y[k] - s / 4 - c[k]) * .6) * .88;
    l = d[i * 4] + y[0] + y[2] + y[4] + y[6];
    r = d[i * 4 + 1] + y[1] + y[3] + y[5] + y[7];
    a[i] = M.tanh(l * .8);
    b[i] = M.tanh(r * .8);
  }
  window.audio = u; //DEV

  g.activeTexture(33987);
  const F0 = X(SM, SM, 34842);
  g.activeTexture(33984);
  const F1 = X(W, H, 34842);
  T(10241, 9987);
  const p1 = Q(SCENE_SRC), p2 = Q(POST_SRC);
  g.useProgram(p1);
  g.uniform1i(U(p1, 'A'), 2);
  const fr = S => [F0, F1, null].map((f, j) => {
    const p = j > 1 ? p2 : p1;
    g.bindFramebuffer(36160, f);
    j > 1 && g.generateMipmap(3553);
    g.useProgram(p);
    j ? g.viewport(0, 0, W, H) : g.viewport(0, 0, SM, SM);
    g.uniform1i(U(p, 'B'), j == 1 ? 3 : 1);
    g.uniform4f(U(p, 'R'), W, H, S, j);
    g.drawArrays(4, 0, 3);
  });
  fr(0);
  g.finish();
  window.fr = fr; window.cv = C; window.gl = g; window.fbo = F1; //DEV
  if (window.CAP) return; //DEV
  P2.innerText = 'click to rise';
  onclick = _ => {
    onclick = 0;
    P0.remove();
    C.requestFullscreen().catch(_ => { });
    const sc = new AudioContext().createBufferSource(), L = _ => {
      z || (sc.start(), z = sc.context.currentTime || 1e-6);
      const S = sc.context.currentTime - z;
      fr(S);
      S < 100 ? requestAnimationFrame(L) : location.reload();
    };
    sc.buffer = u;
    sc.connect(sc.context.destination);
    requestAnimationFrame(L);
  };
})();
