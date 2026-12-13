// PERIHELION - Latent 49 (Gemini 4 Carbon in Antigravity). //DEV stripped in release.
(async () => {
  let W = 1920, H = 1080, t, z = 0, i = 0, k, s, l, r, e = 0, p1, p2, o;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  const D = document, M = Math, N = 512e4;
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100%;height:100%;object-fit:contain;background:#000;cursor:none></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:radial-gradient(#521,#001 70%);color:#fda;text-shadow:0 0 18px#f62;font:5.5vw Georgia;letter-spacing:.3em;cursor:pointer">&#9737;<br>PERIHELION<p id=P2 style=font-size:1.1vw;color:#f84>SYNTHESIZING`;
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
    console.log('compile ' + f.length + ' bytes: ' + (performance.now() - t0 | 0) + ' ms'); //DEV
    return p;
  };
  const X = (w, h, f) => {
    g.bindTexture(3553, t = g.createTexture());
    g.texImage2D(3553, 0, f, w, h, 0, 6408, 5126, null);
    const F = g.createFramebuffer();
    g.bindFramebuffer(36160, F);
    g.framebufferTexture2D(36160, 36064, 3553, t, 0);
    return F;
  };
  const T = (p, v) => g.texParameteri(3553, p, v);

  const x = C.cloneNode().getContext('2d');
  x.canvas.width = 2048;
  x.canvas.height = 512;
  x.textAlign = 'center';
  x.letterSpacing = '42px';
  'PERIHELION,LATENT,GEMINI 4 CARBON / LATENT 49,0.04 AU / JETTISON'.split(',').map((q, j) => {
    x.font = (j < 2 ? 112 - j * 28 : 56) + 'px Georgia';
    x.fillText(q, 1044, j * 128 + 96, 1980);
  });
  g.activeTexture(33985);
  g.bindTexture(3553, g.createTexture());
  g.texImage2D(3553, 0, 6408, 6408, 5121, x.canvas);
  g.generateMipmap(3553);
  T(10241, 9987);

  g.activeTexture(33984);
  X(4096, 1250, 34836);
  g.viewport(0, 0, 4096, 1250);
  g.useProgram(Q(MUSIC_SRC));
  g.drawArrays(4, 0, 3);
  const d = new Float32Array(N * 4);
  g.readPixels(0, 0, 4096, 1250, 6408, 5126, d);
  g.deleteTexture(t);

  const u = new AudioBuffer({ length: N, numberOfChannels: 2, sampleRate: 48e3 }),
    a = u.getChannelData(0), b = u.getChannelData(1),
    E = [1789, 2557, 3671, 1e4].map(n => new Float32Array(n)),
    y = [0, 0, 0, 0], c = [0, 0, 0, 0];
  for (; i < N; i++) {
    s = 0;
    for (k = 4; k--;) s += y[k] = E[k][i % E[k].length];
    for (k = 4; k--;) E[k][i % E[k].length] = d[i * 4 + 2 + (k & 1)] * .22 + (c[k] += (y[k] - s / 2 - c[k]) * .44) * .85;
    l = d[i * 4] + y[0] * .85 + y[2] * .55;
    r = d[i * 4 + 1] + y[1] * .85 + y[3] * .55;
    e = M.max(M.abs(l), M.abs(r), e * .99996);
    s = 1 / (.38 + e);
    a[i] = M.tanh(l * s) * .86;
    b[i] = M.tanh(r * s) * .86;
  }
  window.audio = u; //DEV

  const F = X(W, H, 34842);
  T(10242, 33071);
  T(10243, 33071);
  T(10241, 9987);
  p1 = Q(SCENE_SRC);
  g.useProgram(p2 = Q(POST_SRC));
  g.uniform1i(g.getUniformLocation(p2, 'B'), 1);
  g.viewport(0, 0, W, H);
  const fr = S => [p1, p2].map((p, j) => {
    g.bindFramebuffer(36160, j ? null : F);
    j && g.generateMipmap(3553);
    g.useProgram(p);
    g.uniform4f(g.getUniformLocation(p, 'R'), W, H, S, 0);
    g.drawArrays(4, 0, 3);
  });
  fr(0);
  g.finish();
  window.fr = fr; window.cv = C; window.gl = g; window.fbo = F; //DEV
  if (window.CAP) return; //DEV
  P2.innerText = 'CLICK TO LAUNCH';
  o = P0;
  onclick = function play() {
    onclick = 0;
    o.remove();
    C.requestFullscreen().catch(_ => {});
    const sc = new AudioContext().createBufferSource(), L = _ => {
      z || (sc.start(), z = sc.context.currentTime || 1e-6);
      const S = sc.context.currentTime - z;
      fr(M.min(S, 106.66));
      if (S < 106.67) requestAnimationFrame(L);
      else {
        D.exitFullscreen().catch(_ => {});
        D.body.append(o);
        onclick = play;
        z = 0;
        sc.context.close();
        P2.innerText = 'CLICK TO REPLAY';
      }
    };
    sc.buffer = u;
    sc.connect(sc.context.destination);
    requestAnimationFrame(L);
  };
})();
