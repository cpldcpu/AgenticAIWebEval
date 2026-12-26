// ABANICO / Latent 79
(async()=>{
// SCORE — each column holds the last onset on each stave.
const score=new Float32Array(1024*9*4);
// Row 8 is the shared conductor. At 48 kHz all these sample indices are exact.
const beat=x=>Math.round(x*6000+
 (x<64||x>=320&&x<448?3900*Math.sin(x*Math.PI/16)+1400*Math.sin(x*Math.PI/8):0)
 +Math.max(0,1-Math.abs(x-624)/16)**2*17500
 +Math.min(1,Math.max(0,(x-832)/48))**2*34000);
for(let x=0;x<1024;x++)score[32768+4*x]=beat(x);
const pitch=c=>c.charCodeAt(0)-97;
const changes={
 D:'jcfj',N:'iehj',C:'hcfj',G:'gchl',B:'fcfk',g:'cchk',A:'ebeh',E:'lchk',
 F:'afjm',V:'haek',f:'efjm',M:'jcgj'
};
const theme=[
 'j.of--ec','n--j.ehn','o.qr-qom','l--h.chl',
 'm-kf--ck','j-hc--hk','jhebh-qn','o---.cfj'
];
const tune=[
 '........','........','........','....ehjn',
 ...theme,
 'j.of--ec','n--j.ehn','o.qr-qom','l--h.chl',
 'k-moro-k','h.koh.ck','ehjnq-hn','o---....',
 'm---j-fj','k--q--mk','j---f-aj','c---.cfj',
 'k--oh-kc','e--mk-ea','f---j-mr','q---....',
 'o.rj.rof','k.oh.okc','m.qk.qme','j.mf.mja',
 'k.orokfc','h.kohkch','benqnhen','o--j.fec',
 '........','........','....behj','n.......',
 ...theme.slice(0,4),
 'r--ok-ro','t--okohk','q-hnq-tn','v---ro-j',
 'k-orokfc','h-kohkch','j--eq-hn','o--j.fec',
 'j.of--ec','n--j.ehn','o-----..','c.......'
];
const harmony='DgAA'+'DNCGBgAD'.repeat(2)+'FVfDgVFA'+'DgVFBEAD'+'BgAA'+'DNCGBgAD'+'BgADDADM';
const put=(i,x,m,l,v)=>{
 score.set([m,x,l,v],4*(1024*i+x));
};
for(let b=0;b<56;b++){
 const x=b*16,h=harmony[b], [root,...keys]=[...changes[h]].map(pitch),
 low=29+root, soft=b>=20&&b<28, big=b>=40&&b<48,
 stop=b==39||b==55, thin=b<4||b>=36&&b<39||b==54,
 power=b==55?.68:b==54?.85:b==39?1.17:big?1.11+.018*(b-40):soft?.82:b>=28&&b<36?.76+(b-28)*.065:
    thin?.73+.06*(b%4):b>=48?1.1-.05*(b-48):.88+.035*(b%4);
 const line=(i,s,base,v)=>{
   for(let j=0;j<8;j++)if(s[j]>='a'){
     let l=1;
     while(s[j+l]=='-')l++;
     put(i,x+2*j,base+pitch(s[j]),2*l-(l==1?.42:.08),v*power*(j%3?.88:1));
   }
 };
 line(0,tune[b],60,soft?.71:1);
 if(b>=12&&b<20||soft||big||b>=48&&b<52){
   let j=big?b-40:(b-12)%8;
   line(1,soft?['r--om-jm','q--mk--q','r---m-jm','o-rv--ro','t--ok-hk','m--q--mk','j---m--r','q-hnq-hn'][j]:
    big?['v--r-o-r','t--q--nv','v---om-r','t--lo--t','w--rr-or','w--t-okt','q-tvn-qt','v--r-o--'][j]:
    ['f--c.j-c','e--b.e-h','f--j.a-c','h--l.h-c','f--c.f-k','c--k.h-c','b--e.h-b','c--f.j-c'][j],60,soft?1.18:big?.98:.83);
 }
 // Sixteenth-note turns on the dominant. Each replaces the eighth at its start.
 const run={18:'jhebhjkj',27:'qnhjehjn',34:'qnhjebeh',46:'qnhehjkj',50:'jhebehjn'}[b];
 if(run)for(let j=0;j<8;j++)put(0,x+8+j,60+pitch(run[j]),.95,power*(.78+j*.027));
 if(b==55)put(0,x,74,6,.68);
 // Fleeting turns, and a response from the violin
 if([5,13,41,53].includes(b)){
    put(0,x+12,67,1,.71*power);
    put(0,x+13,69,.9,.79*power);
 }
 if(b==36||b==37)line(1,b==36?'r---o-kf':'o---k-hc',60,.95);
 // Stretch the answer across the offbeat guitar in the chase.
 if(b>=28&&b<36)line(1,['..f---j-','..h---k-','..e---k-','..f---j-','o---r---','o---k---','h--beh-n','o---....'][b-28],60,.86);
 

 for(let t of stop?[0]:thin||soft?[0,8]:big||b>=28&&b<36?[0,4,8,12]:[0,6,12]){
   let accent=(t?.83:1)*(thin?.66:soft?.8:.9);
   let answer={D:7,A:7,B:7,g:7,F:7,V:7,E:6,M:7,G:3,C:5,N:8,f:3}[h];
   put(2,x+t,low+(t==8||t==6?answer:t==12&&b%2?12:0),thin||soft?6.6:t==12?2.45:3.3,power*accent);
   if(!thin&&!soft&&b!=55)put(6,x+t,36,3,power*accent);
 }
 for(let i=0;i<3;i++){
   let ar=thin||soft;
   let rhythm=big?[0,3,6,10,12]:b>=28&&b<36?[2,6,10,14]:b>=12&&b<20?[0,4,6,12,14]:[0,6,12];
   for(let t of stop?[0]:ar?[2+i*2,14-i*2]:rhythm)
     put(3+i,x+t,48+keys[i],Math.min(15.27-t,b==55?7:ar?3.92:big||b>=12&&b<20?1.84:2.9),power*(t%6?.69:.96));
 }
 if(!stop&&!thin&&!soft&&b!=19)
 for(let t of b%4==2?[4,10,12,13,14,15]:big?[2,4,7,10,12,14]:b%2?[4,7,10,14]:[4,10,14])
   put(7,x+t,80,1,power*(t%4?.56:1));
}
// Low box knocks, then the short loud V and quiet major I.
for(let x of [57,59,314,317,630,634,637])put(7,x,40,1,.75);
for(let i=0;i<6;i++)if(i!=1){
 for(let x=872;x<880;x++)score[4*(i*1024+x)]=0;
 put(i,874,[73,0,33,49,52,55][i],3.7,1.18);
}
put(0,864,74,7,.8);
put(5,870,57,3,.8);
for(let i=0;i<8;i++)for(let x=1;x<1024;x++){
 let k=4*(i*1024+x);
 if(!score[k])score.copyWithin(k,k-4,k);
}
// END SCORE
  let W = 1920, H = 1080, t, z = 0, i = 0, k, s, l, r, e = 0;
  if (window.CAPW) { W = CAPW; H = CAPH } //DEV
  const D = document;
  D.title='Abanico / Latent 79';
  D.body.innerHTML = `<canvas id=C width=${W} height=${H} style=position:fixed;inset:0;width:100vw;height:100vh;object-fit:contain;background:#000;cursor:none></canvas><div id=P0 style="position:fixed;inset:0;display:grid;place-content:center;text-align:center;background:repeating-conic-gradient(from -60deg at 50% 110%,#430f20,#ab2422 4deg,#69111e 4deg,#310e20 8deg);color:#ffd691;font:italic 10vw Georgia;cursor:pointer">Abanico<div id=P2 style="margin:1em;font:1.2vw Georgia;letter-spacing:.4em"></div></div>`;
  // show a status line and let the browser paint it before the next blocking step
  const Y = s => (P2.innerText = s, new Promise(r => requestAnimationFrame(_ => setTimeout(r, 60))));
  await Y('LATENT 79   /   SYNTHESIZING');
  const g = C.getContext('webgl2');
  g.getExtension('EXT_color_buffer_float');

  // program from fragment source; fullscreen triangle from gl_VertexID
  const Q = f => {
    const p = g.createProgram();
    const t0 = performance.now(); //DEV
    ['#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}', f].map((s, i) => {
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

  g.activeTexture(33985);
  g.bindTexture(3553,g.createTexture());
  g.texImage2D(3553,0,34836,1024,9,0,6408,5126,score);
  g.texParameteri(3553,10241,9728);
  g.texParameteri(3553,10240,9728);
  g.activeTexture(33984);
  const use=p=>{
    g.useProgram(p);
    g.uniform1i(g.getUniformLocation(p,'B'),1);
  };
  // music: one pixel per sample, rendered by the GPU; xy dry, zw the send to the hall
  X(4000, 1392, 34836);
  g.viewport(0, 0, 4000, 1392);
  use(Q(MUSIC_SRC));
  g.drawArrays(4, 0, 3);
  const d = new Float32Array(22272000);
  g.readPixels(0, 0, 4000, 1392, 6408, 5126, d);
  g.deleteTexture(t);
  // the hall: four damped delay lines mixed by a Householder matrix; then a soft saturation
  const u = new AudioBuffer({ length: 5568000, numberOfChannels: 2, sampleRate: 48e3 }), a = u.getChannelData(0), b = u.getChannelData(1),
    E = [2203, 2917, 3571, 4409].map(n => new Float32Array(n)), y = [0, 0, 0, 0], c = [0, 0, 0, 0];
  for (; i < 5568000; i++) {
    s = 0;
    for (k = 4; k--;) s += y[k] = E[k][i % E[k].length];
    for (k = 4; k--;) E[k][i % E[k].length] = d[i * 4 + 2 + (k & 1)] * .235 + (c[k] += (y[k] - s / 2 - c[k]) * .45) * .88;
    l = d[i * 4] + y[0] - y[2] * .65;
    r = d[i * 4 + 1] + y[1] - y[3] * .65;
    a[i] = .94*Math.tanh(l*.52);
    b[i] = .94*Math.tanh(r*.52);
  }
  window.audio = u; //DEV

  // visuals
  await Y('LATENT 79   /   TUNING UP');
  const F = X(W, H, 34842), p1 = Q(SCENE_SRC), p2 = Q(POST_SRC);
  g.texParameteri(3553, 10242, 33071);
  g.texParameteri(3553, 10243, 33071);
  g.texParameteri(3553, 10241, 9987); // trilinear, so the blur from the coarse mip levels is smooth
  g.viewport(0, 0, W, H);
  const fr = T => {
    g.bindFramebuffer(36160, F);
    use(p1);
    g.uniform4f(g.getUniformLocation(p1, 'R'), W, H, T, 0);
    g.drawArrays(4, 0, 3);
    g.bindFramebuffer(36160, null);
    g.generateMipmap(3553);
    g.useProgram(p2);
    g.uniform4f(g.getUniformLocation(p2, 'R'), W, H, T, 0);

    g.drawArrays(4, 0, 3);
  };
  fr(0);
  g.readPixels(0, 0, 1, 1, 6408, 5121, new Uint8Array(4));
  window.fr = fr; window.cv = C; window.gl = g; window.fbo = F; //DEV
  if (window.CAP) return; //DEV
  P2.innerText='LATENT 79   /   click to play   /   ASTRA';
  onclick = function play(e) {
    onclick = 0;
    const due=FRAME_PACER(),cover=P0;
    cover.remove();
    C.requestFullscreen();
    const s = new AudioContext().createBufferSource(), L = now => {
      z || (s.start(), z = s.context.currentTime || 1e-6);
      const seconds=s.context.currentTime-z;
      if(due(now)||seconds>=116)fr(Math.min(116,seconds));
      if(seconds<116) requestAnimationFrame(L);
      else {if(D.fullscreenElement)D.exitFullscreen();D.body.append(cover);onclick=play;z=0;s.context.close();P2.innerText='LATENT 79   /   click to replay'}
    };
    s.buffer = u;
    s.connect(s.context.destination);
    requestAnimationFrame(L);
  };
})();
