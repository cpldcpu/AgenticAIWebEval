// ALLA PRIMA - Latent 74. Lines ending in //DEV are stripped from the release.
(async () => {
  let W = 1920, H = +location.hash.slice(1) || 1080, i = 0, k, s, t, l, r, z;
  W = H * 16 / 9 | 0;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  const D = document, M = Math, N = 5529600, n = 64e3;
  D.title = 'ALLA PRIMA';
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100%;height:100%;object-fit:contain;background:#000></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:#ded1ba;color:#1f2148;font:5vw Georgia;letter-spacing:.3em;cursor:pointer">ALLA PRIMA<p id=P2 style=font-size:1.2vw>mixing colours`;
  await new Promise(r => setTimeout(r, 50));
  const g = C.getContext('webgl2', { alpha: false });
  g.getExtension('EXT_color_buffer_float');
  const Q = (v, f) => {
    const p = g.createProgram();
    [v, f].map((c, j) => {
      const h = g.createShader(35633 - j);
      g.shaderSource(h, c);
      g.compileShader(h);
      g.attachShader(p, h);
      if (!g.getShaderParameter(h, 35713)) console.error('SHADER ' + j + ': ' + g.getShaderInfoLog(h)); //DEV
    });
    g.linkProgram(p);
    g.useProgram(p);
    g.uniform1i(g.getUniformLocation(p, 'B'), 1);
    g.uniform1iv(g.getUniformLocation(p, 'A[1]'), [1, 2, 3]);
    return p;
  };
  const X = (u, w, h, f) => {
    g.activeTexture(33984 + u);
    g.bindTexture(3553, t = g.createTexture());
    g.texImage2D(3553, 0, f, w, h, 0, 6408, 5126, null);
    for (k of [10242, 10243]) g.texParameteri(3553, k, u == 1 ? 33648 : 33071);
    g.texParameteri(3553, 10241, 9729);
    g.bindFramebuffer(36160, t.F = g.createFramebuffer());
    g.framebufferTexture2D(36160, 36064, 3553, t, 0);
    g.viewport(0, 0, w, h);
    return t.F;
  };
  const V = '#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}',
    J = SCENE_SRC, Y = j => '#version 300 es\nprecision highp float;\n#define MODE ' + j + '\n' + J;

  // soundtrack: one pixel per stereo sample, dry in xy, reverb send in zw
  X(0, 4096, 1350, 34836);
  Q(V, MUSIC_SRC);
  g.drawArrays(4, 0, 3);
  const d = new Float32Array(N * 4);
  g.readPixels(0, 0, 4096, 1350, 6408, 5126, d);

  X(1, 2048, 2048, 34842);
  Q(V, Y(0));
  g.drawArrays(4, 0, 3);

  // title
  const x = C.cloneNode().getContext('2d');
  x.textAlign = 'center';
  x.font = H / 7 + 'px Georgia';
  x.letterSpacing = H / 40 + 'px';
  x.fillText('ALLA PRIMA', W / 2, H * .83);
  x.font = H / 30 + 'px Georgia';
  x.letterSpacing = '1px';
  x.fillText('LATENT 74', W * .92, H * .955);
  g.activeTexture(33987);
  g.bindTexture(3553, g.createTexture());
  g.texImage2D(3553, 0, 6408, 6408, 5121, x.canvas);
  g.texParameteri(3553, 10241, 9729);

  const F0 = X(0, W, H, 34842), F1 = X(2, W, H, 34842),
    p = [Q(V, Y(1)), Q(Y(2), Y(3)), Q(V, POST_SRC)];
  g.blendFunc(1, 771);
  const fr = S => p.map((p, j) => {
    g.bindFramebuffer(36160, [F0, F1, null][j]);
    g.useProgram(p);
    // the last picture is finished at 109 s
    g.uniform4f(g.getUniformLocation(p, 'R'), W, H, j > 1 ? S : M.min(S, 109), n);
    if (j == 1) {
      g.clearColor(0, 0, 0, 0);
      g.clear(16384);
      g.enable(3042);
      g.drawArraysInstanced(5, 0, 4, n);
      g.disable(3042);
    } else g.drawArrays(4, 0, 3);
  });

  // hall
  const u = new AudioBuffer({ length: N, numberOfChannels: 2, sampleRate: 48e3 }),
    a = u.getChannelData(0), b = u.getChannelData(1),
    E = [1447, 1811, 2311, 2861, 3463, 4099, 4817, 5417].map(n => new Float32Array(n)),
    y = E.map(_ => 0), c = E.map(_ => 0);
  for (; i < N; i++) {
    s = 0;
    for (k = 8; k--;) s += y[k] = E[k][i % E[k].length];
    for (k = 8; k--;) E[k][i % E[k].length] = d[i * 4 + 2 + (k & 1)] * .25 + (c[k] += (y[k] - s / 4 - c[k]) * .5) * .94;
    a[i] = M.tanh(d[i * 4] + y[0] + y[2] + y[4] + y[6]);
    b[i] = M.tanh(d[i * 4 + 1] + y[1] + y[3] + y[5] + y[7]);
  }
  window.audio = u; window.fr = fr; window.cv = C; window.gl = g; //DEV
  if (window.CAP) return; //DEV
  fr(30);
  g.finish();
  P2.innerText = 'click to paint';
  const cover = P0;
  onclick = function play() {
    onclick = 0;
    cover.remove();
    C.style.cursor = 'none';
    C.requestFullscreen().catch(_ => 0);
    const due = FRAME_PACER(), sc = new AudioContext().createBufferSource();
    sc.buffer = u;
    sc.connect(sc.context.destination);
    sc.start();
    z = 0;
    const L = now => {
      // start with the sound, then follow the display clock
      if (sc.context.currentTime > 0) z = z || now;
      s = z && (now - z) / 1e3;
      if (s < 115.2) {
        if (due(now)) fr(s);
        requestAnimationFrame(L);
      } else {
        sc.context.close();
        C.style.cursor = '';
        D.body.append(cover);
        onclick = play;
      }
    };
    requestAnimationFrame(L);
  };
})();
