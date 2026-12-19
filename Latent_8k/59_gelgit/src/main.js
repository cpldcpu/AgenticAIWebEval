// GELGIT / Latent 59. Offline WebGL2 player; lines ending in //DEV are stripped from the release.
(async () => {
  let W = 1920, H = 1080, t, i = 0, k, s, l, r, z = 0, F;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  const D = document, M = Math, N = 4032000;
  D.title = 'GELGIT / LATENT 59 / WebGL2 8K';
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100%;height:100%;object-fit:contain;background:#030b12;cursor:none></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:radial-gradient(ellipse at 50% 42%,#173c4b,#071a26 65%,#030b12);color:#f2d8a0;cursor:pointer;user-select:none"><div style="font:1.1vw Arial;letter-spacing:.5em;color:#c99b5f">LATENT 59</div><span id=mark style="font:bold 8vw Georgia;letter-spacing:.12em;text-shadow:0 0 .35em #c9853d">GELGIT</span><p id=P2 style="font:1vw Arial;letter-spacing:.3em;color:#d9c9a8">SYNTHESIZING</p></div>`;
  await new Promise(r => requestAnimationFrame(() => setTimeout(r, 60)));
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
  const X = (w, h, f) => {
    g.bindTexture(3553, t = g.createTexture());
    g.texImage2D(3553, 0, f, w, h, 0, 6408, 5126, null);
    T(10242, 33071); T(10243, 33071); T(10241, 9729);
    g.bindFramebuffer(36160, F = g.createFramebuffer());
    g.framebufferTexture2D(36160, 36064, 3553, t, 0);
    return F;
  };

  // 84 seconds at 48 kHz: one float RGBA pixel per stereo sample.
  X(4200, 960, 34836);
  g.viewport(0, 0, 4200, 960);
  const pm = Q(MUSIC_SRC);
  g.useProgram(pm);
  g.drawArrays(4, 0, 3);
  const d = new Float32Array(N * 4);
  g.readPixels(0, 0, 4200, 960, 6408, 5126, d);
  g.deleteTexture(t);

  // Eight generated text rows; no font or image is shipped.
  const x = C.cloneNode().getContext('2d');
  x.canvas.width = 2048; x.canvas.height = 1024;
  x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#fff';
  ['GELGIT', 'BATTAL', 'TARAKLI', 'GELGIT', 'BULBUL YUVASI', 'THE LIFT'].map((q, j) => {
    x.font = (j ? 'bold 58px Arial' : 'bold 128px Georgia');
    x.letterSpacing = (j ? 18 : 24) + 'px';
    x.fillText(q, 1034, j * 128 + 64, 1980);
  });
  x.font = 'bold 44px Arial'; x.letterSpacing = '8px';
  x.fillText('LATENT 59   /   MISTRAL 5 FLASH', 1034, 6 * 128 + 64, 1980);
  x.font = 'italic 40px Georgia'; x.letterSpacing = '10px';
  x.fillText('COLOUR ON WATER / NINE-EIGHT', 1034, 7 * 128 + 64, 1980);
  g.activeTexture(33985);
  g.bindTexture(3553, g.createTexture());
  g.texImage2D(3553, 0, 6408, 6408, 5121, x.canvas);
  g.generateMipmap(3553); T(10241, 9987);

  // Eight-line feedback-delay hall, gentle low-pass and a soft limiter.
  const u = new AudioBuffer({ length: N, numberOfChannels: 2, sampleRate: 48e3 }),
    a = u.getChannelData(0), b = u.getChannelData(1);
  const E = [1447, 1811, 2311, 2861, 3463, 4099, 4817, 5417].map(n => new Float32Array(n)),
    y = [0, 0, 0, 0, 0, 0, 0, 0], c = [0, 0, 0, 0, 0, 0, 0, 0];
  let L1 = 0, L2 = 0, R1 = 0, R2 = 0;
  for (; i < N; i++) {
    s = 0;
    for (k = 8; k--;) s += y[k] = E[k][i % E[k].length];
    for (k = 8; k--;) E[k][i % E[k].length] = d[i * 4 + 2 + (k & 1)] * .25 + (c[k] += (y[k] - s / 4 - c[k]) * .6) * .898;
    l = d[i * 4] + y[0] + y[2] + y[4] + y[6];
    r = d[i * 4 + 1] + y[1] + y[3] + y[5] + y[7];
    L1 += .7 * (l - L1); L2 += .7 * (L1 - L2);
    R1 += .7 * (r - R1); R2 += .7 * (R1 - R2);
    s = M.min(1, (N - i) / 48000);
    a[i] = M.tanh(L2 * .72) * s;
    b[i] = M.tanh(R2 * .72) * s;
  }
  window.audio = u; //DEV

  P2.innerText = 'LATENT 59   /   COMBING THE SIZE';
  await new Promise(requestAnimationFrame);
  g.activeTexture(33984);
  const F1 = X(W, H, 34842), p1 = Q(SCENE_SRC), p2 = Q(POST_SRC);
  T(10241, 9987);
  const fr = S => [p1, p2].map((p, j) => {
    g.bindFramebuffer(36160, j ? null : F1);
    g.viewport(0, 0, W, H);
    if (j) g.generateMipmap(3553);
    g.useProgram(p);
    g.uniform1i(U(p, 'A'), j ? 0 : 2);
    g.uniform1i(U(p, 'B'), 1);
    let power = 0;
    for (let n = 0; n < 1920; n += 12) power += (a[(S * 48000 - n) | 0] || 0) ** 2;
    g.uniform4f(U(p, 'R'), W, H, j ? M.abs(S) : S, M.sqrt(power / 160));
    g.drawArrays(4, 0, 3);
  });
  window.fr = fr; window.cv = C; window.gl = g; window.fbo = F1; //DEV
  if (window.CAP) return; //DEV
  const cover = P0;
  const label = l => P2.innerText = 'LATENT 59' + (l || '   /   CLICK TO FLOAT');
  fr(46);
  cover.style.cssText += ';background:linear-gradient(90deg,#030b12fa,#030b12b8 48%,transparent 88%);place-content:center start;padding-left:7vw;text-align:left';
  label();
  onclick = function play() {
    onclick = 0;
    cover.remove();
    C.requestFullscreen().catch(() => { });
    const sc = new AudioContext().createBufferSource(), loop = _ => {
      z || (sc.start(), z = sc.context.currentTime || 1e-6);
      const S = sc.context.currentTime - z;
      fr(S);
      if (S < 84) requestAnimationFrame(loop);
      else {
        if (D.fullscreenElement) D.exitFullscreen();
        sc.context.close(); D.body.append(cover);
        label('   /   CLICK TO REPLAY'); z = 0; onclick = play;
      }
    };
    sc.buffer = u; sc.connect(sc.context.destination);
    requestAnimationFrame(loop);
  };
})();
