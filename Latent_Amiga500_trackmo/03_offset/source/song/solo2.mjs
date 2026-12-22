import { renderSong } from './render.mjs';
import * as S from './synth.mjs';
const sr=44100, tb = bar => Math.round(bar * 104 * 71051 / S.CCK * sr);
const [a,b]=[tb(24),tb(36)];
const pw=x=>{let s=0;for(const v of x)s+=v*v;return s/x.length};
let tot=null;
for (const only of [null,['stream'],['lead'],['top']]) {
  const r = renderSong({only});
  const m = new Float64Array(b-a); for(let i=0;i<b-a;i++) m[i]=0.5*(r.L[a+i]+r.R[a+i]);
  const hp = S.filt(S.filt(m,'hp',sr,2000,0.7071),'hp',sr,2000,0.7071);
  const lp = S.filt(S.filt(m,'lp',sr,150,0.7071),'lp',sr,150,0.7071);
  const p=pw(m); if(!tot) tot=p;
  console.log((only?only[0]:'all').padEnd(7),'power/total',(p/tot).toFixed(3),' >2k/total',(pw(hp)/tot).toFixed(3),' <150/total',(pw(lp)/tot).toFixed(3));
}
