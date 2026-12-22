import { renderSong } from './render.mjs';
import * as S from './synth.mjs';
const sr=44100, tb = bar => Math.round(bar * 104 * 71051 / S.CCK * sr);
const wins = { chorus1:[24,36], bridge:[36,48], verse:[8,16], brk:[16,20] };
const rms=(a,b,e)=>{let s=0;for(let i=b;i<e;i++)s+=a[i]*a[i];return 20*Math.log10(Math.sqrt(s/(e-b))+1e-9)};
for (const only of [null,['stream'],['lead'],['top']]) {
  const r = renderSong({only});
  console.log(only? only[0]:'all', Object.entries(wins).map(([n,[a,b]])=>`${n} L${rms(r.L,tb(a),tb(b)).toFixed(1)} R${rms(r.R,tb(a),tb(b)).toFixed(1)}`).join('  '));
}
