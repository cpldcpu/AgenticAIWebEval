// INTERFERENCE / Latent 61. Volumetric coherent waves and a GPU score. //DEV lines are stripped from release.
(async () => {
  let W = 1920, H = 1080, SS = 1, QL = 64, t, i = 0, k, s, l, r, z = 0, F;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  if (window.CAP) SS = 2; //DEV
  if (window.SS) SS = +window.SS; //DEV
  if (window.QUAL) QL = +window.QUAL; //DEV
  const D = document, M = Math, N = 2880000;
  D.title = 'INTERFERENCE / LATENT 61 / WebGL2 8K';
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100%;height:100%;object-fit:contain;background:#000;cursor:none></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:radial-gradient(ellipse at 50% 45%,#172b3d,#070b14 60%,#000);color:#eef4ff;cursor:pointer;user-select:none"><div style="font:1vw Arial;letter-spacing:.5em;color:#8cc9e8">LATENT 61</div><span id=mark style="font:bold 7vw Arial Black,Arial;letter-spacing:.08em;text-shadow:0 0 .3em #8b5cf6">INTERFERENCE</span><p id=P2 style="font:1vw Arial;letter-spacing:.25em;color:#b7c3d0">SYNTHESIZING</p></div>`;
  await new Promise(r => requestAnimationFrame(() => setTimeout(r, 60)));
  const g = C.getContext('webgl2');
  g.getExtension('EXT_color_buffer_float');
  const Q = f => {
    const p = g.createProgram();
    const t0 = performance.now(); //DEV
    ['#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}', f].map((c, j) => {
      const h = g.createShader(35633 - j);
      g.shaderSource(h, c); g.compileShader(h); g.attachShader(p, h);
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

  // 60 seconds at 48 kHz, one float RGBA pixel per stereo sample.
  X(3000, 960, 34836);
  g.viewport(0, 0, 3000, 960);
  const pm = Q(MUSIC_SRC);
  g.useProgram(pm); g.drawArrays(4, 0, 3);
  const d = new Float32Array(N * 4);
  g.readPixels(0, 0, 3000, 960, 6408, 5126, d);
  g.deleteTexture(t);

  // Eight generated text rows; no font file or image is shipped.
  const x = C.cloneNode().getContext('2d');
  x.canvas.width = 2048; x.canvas.height = 1024;
  x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#fff';
  ['INTERFERENCE', '01 / SOURCE', '02 / LOOM', '03 / SPECTRUM', '04 / COHERENCE', 'LATENT 61   /   MISTRAL 5 NANO', 'EVERY WAVE LEAVES A SHADOW', 'EIGHT KILOBYTES / INFINITE STATES'].map((q, j) => {
    x.font = j ? (j > 4 ? 'bold 36px Arial' : 'bold 48px Arial') : 'bold 128px Arial Black,Arial';
    x.letterSpacing = (j ? 14 : 20) + 'px';
    x.fillText(q, 1034, j * 128 + 64, 1980);
  });
  g.activeTexture(33985);
  g.bindTexture(3553, g.createTexture());
  g.texImage2D(3553, 0, 6408, 6408, 5121, x.canvas);
  g.generateMipmap(3553); T(10241, 9987);

  // Six-line hall, reconstruction filter, limiter and post-hall ending fade.
  const u = new AudioBuffer({ length: N, numberOfChannels: 2, sampleRate: 48e3 }),
    a = u.getChannelData(0), b = u.getChannelData(1);
  const E = [1447, 1811, 2311, 2861, 3463, 4099].map(n => new Float32Array(n)),
    D1 = new Float32Array(24000), D2 = new Float32Array(24000),
    y = [0, 0, 0, 0, 0, 0], c = [0, 0, 0, 0, 0, 0];
  let L1 = 0, L2 = 0, R1 = 0, R2 = 0;
  for (; i < N; i++) {
    s = 0;
    for (k = 6; k--;) s += y[k] = E[k][i % E[k].length];
    for (k = 6; k--;) E[k][i % E[k].length] = d[i * 4 + 2 + (k & 1)] * .22 + (c[k] += (y[k] - s / 3 - c[k]) * .65) * .90;
    l = d[i * 4] + y[0] + y[2] + y[4];
    r = d[i * 4 + 1] + y[1] + y[3] + y[5];
    const el = D1[i % 24000], er = D2[i % 24000];
    D1[i % 24000] = l + er * .32; D2[i % 24000] = r + el * .32;
    l += el * .22; r += er * .22;
    L1 += .82 * (l - L1); L2 += .82 * (L1 - L2);
    R1 += .82 * (r - R1); R2 += .82 * (R1 - R2);
    s = M.min(1, (N - i) / 36000); s *= s;
    a[i] = M.tanh(L2 * 1.9) * s; b[i] = M.tanh(R2 * 1.9) * s;
  }
  window.audio = u; //DEV

  P2.innerText = 'LATENT 61   /   POLISHING THE WAVES';
  await new Promise(requestAnimationFrame);
  g.activeTexture(33984);
  const F1 = X(W * SS | 0, H * SS | 0, 34842), tex = t, p1 = Q(SCENE_SRC), p2 = Q(POST_SRC);
  T(10241, 9987);
  const resize = () => {
    g.activeTexture(33984); g.bindTexture(3553, tex);
    g.texImage2D(3553, 0, 34842, W * SS | 0, H * SS | 0, 0, 6408, 5126, null);
  };
  const fr = S => [p1, p2].map((p, j) => {
    g.bindFramebuffer(36160, j ? null : F1);
    const w = j ? W : (W * SS | 0), h = j ? H : (H * SS | 0);
    g.viewport(0, 0, w, h);
    if (j) g.generateMipmap(3553);
    g.useProgram(p);
    g.uniform1i(U(p, 'A'), j ? 0 : 2); g.uniform1i(U(p, 'B'), 1);
    g.uniform4f(U(p, 'R'), w, h, j ? M.abs(S) : S, j ? 0 : QL);
    g.drawArrays(4, 0, 3);
  });
  fr(2); g.readPixels(0, 0, 1, 1, 6408, 5121, new Uint8Array(4));
  window.fr = fr; window.cv = C; window.gl = g; window.fbo = F1; //DEV
  window.profile = (s, q) => { SS = s; QL = q; resize() }; //DEV
  if (window.CAP) return; //DEV

  // Warm up, then measure each rung directly and choose the highest below 13 ms.
  const test = () => {
    const n = performance.now(); fr(20);
    g.readPixels(0, 0, 1, 1, 6408, 5121, new Uint8Array(4));
    return performance.now() - n;
  };
  test();
  const levels = [.75, 1, 1.5, 2, 2.5, 3, 4];
  let index = 0, auto = true;
  for (let j = 0; j < levels.length; j++) {
    SS = levels[j]; resize();
    const n = [test(), test(), test()].sort((a, b) => a - b)[1];
    if (n < 13) index = j;
  }
  SS = levels[index]; resize();
  const cover = P0;
  const select = () => P2.innerText = 'LATENT 61   /   CLICK TO ENTER   /   ' + levels[index] + 'X SS   /   ' + QL + ' STEPS';
  cover.style.cssText += ';background:linear-gradient(90deg,#000f,#000a 48%,transparent 90%);place-content:center start;padding-left:7vw;text-align:left';
  select(); fr(2);
  onkeydown = e => {
    if (cover.isConnected && e.key.startsWith('Arrow')) {
      auto = false;
      index = M.max(0, M.min(levels.length - 1, index + (e.key == 'ArrowRight') - (e.key == 'ArrowLeft')));
      SS = levels[index]; resize(); select(); fr(2);
    }
  };
  onclick = function play() {
    onclick = 0; cover.remove(); C.requestFullscreen().catch(() => { });
    let frames = 0, stamp = 0;
    const sc = new AudioContext().createBufferSource(), loop = _ => {
      z || (sc.start(), z = sc.context.currentTime || 1e-6);
      const S = sc.context.currentTime - z;
      if (auto && index > 0 && ++frames == 30) {
        if (S - stamp > .6) { index--; SS = levels[index]; resize() }
        stamp = S; frames = 0;
      }
      fr(S);
      if (S < 60) requestAnimationFrame(loop);
      else {
        if (D.fullscreenElement) D.exitFullscreen();
        sc.context.close(); fr(2); D.body.append(cover);
        select(); P2.innerText = P2.innerText.replace('CLICK TO ENTER', 'CLICK TO REPLAY'); z = 0; onclick = play;
      }
    };
    sc.buffer = u; sc.connect(sc.context.destination); requestAnimationFrame(loop);
  };
})();
