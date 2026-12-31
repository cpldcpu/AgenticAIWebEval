// node tools/names.mjs marked.txt out.html [seconds] [workers] -- searches variable names and equivalent spellings by Brotli size.
// Input comes from mark.py: @Jx@ script name, @Gx@ shader name; alternatives sit between the Latin-1 characters AB, A6 and BB.
// out.html.json keeps the best names; a second run continues from them.
import {Worker,isMainThread,workerData,parentPort} from 'worker_threads';import fs from 'fs';import z from 'zlib';const k=z.constants;
const C=(b,w,m)=>z.brotliCompressSync(b,{params:{[k.BROTLI_PARAM_MODE]:m,[k.BROTLI_PARAM_QUALITY]:11,[k.BROTLI_PARAM_LGWIN]:w,[k.BROTLI_PARAM_SIZE_HINT]:b.length}});
const bits=o=>o.length*8-Math.clz32(o[o.length-1])+24;
function parse(s){const ids=[],alts=[],parts=[];const re=/@(\w+)@/g;
 const seg=t=>{const out=[];let l=0,m;const r=/@(\w+)@/g;while(m=r.exec(t)){out.push(t.slice(l,m.index));let i=ids.indexOf(m[1]);if(i<0)i=ids.push(m[1])-1;out.push(i);l=r.lastIndex}out.push(t.slice(l));return out};
 let l=0,m;const r=/\xab([\s\S]*?)\xbb/g;while(m=r.exec(s)){parts.push([seg(s.slice(l,m.index))]);parts.push(m[1].split('\xa6').map(seg));alts.push(parts.length-1);l=r.lastIndex}parts.push([seg(s.slice(l))]);return{ids,alts,parts}}
const src=fs.readFileSync(isMainThread?process.argv[2]:workerData.src,'latin1');const P=parse(src);
const AL='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_$'.split('');
const gen=(n,c)=>{let o='',ai=0;for(const p of P.parts){const s=p.length>1?p[c[ai++]]:p[0];for(const t of s)o+=typeof t=='number'?n[t]:t}return Buffer.from(o,'latin1')};
if(isMainThread){const [,,s,out,sec='45',nw='12']=process.argv;let best=null,done=0,it=0;
 for(let i=0;i<+nw;i++){const w=new Worker(new URL(import.meta.url),{workerData:{src:s,sec:+sec,seed:i,init:fs.existsSync(out+'.json')?JSON.parse(fs.readFileSync(out+'.json')):null}});w.on('error',e=>console.log(e));w.on('message',r=>{it+=r.it;if(!best||r.b<best.b)best=r;if(++done==+nw){const h=gen(best.n,best.c);let bb=null;for(const m of[0,1,2])for(let w=10;w<25;w++){const o=C(h,w,m);if(!bb||bits(o)<bits(bb))bb=o}
 fs.writeFileSync(out,h);fs.writeFileSync(out+'.br',bb);fs.writeFileSync(out+'.json',JSON.stringify({names:Object.fromEntries(P.ids.map((x,i)=>[x,best.n[i]])),c:best.c,b:best.b}));console.log(out,'raw',h.length,'br',bb.length,'bits',bits(bb),'tries',it)}})}
}else{const R=Math.random,ri=n=>R()*n|0;const I=workerData.init,F=(n,c)=>{const h=gen(n,c);return Math.min(bits(C(h,16,0)),bits(C(h,16,1)))};
 const N=P.ids.length;const start=()=>{const n=[];const u=new Set;if(I&&workerData.seed%4<3)P.ids.forEach((x,i)=>{const v=I.names[x];if(v&&!u.has(x[0]+v)){n[i]=v;u.add(x[0]+v)}});for(let i=0;i<N;i++)if(!n[i]){let v;do v=AL[ri(AL.length)];while(u.has(P.ids[i][0]+v));n[i]=v;u.add(P.ids[i][0]+v)}
 const c=P.alts.map((a,i)=>I&&workerData.seed%4<3&&I.c.length==P.alts.length?Math.min(I.c[i],P.parts[a].length-1):0);return[n,c]};
 let[n,c]=start(),b=F(n,c),B={b,n:[...n],c:[...c]},it=0;const t0=Date.now(),D=workerData.sec*1e3;let t;const T0=I?3:7;
 while((t=(Date.now()-t0)/D)<1){it++;const T=T0*(1-t)**1.5+.15;const n2=[...n],c2=[...c];for(let q=R()<.3?2:1;q--;){if(P.alts.length&&R()<.35){const i=ri(c2.length);c2[i]=ri(P.parts[P.alts[i]].length)}else{const i=ri(N),v=AL[ri(AL.length)],o=n2.findIndex((y,j)=>y==v&&P.ids[j][0]==P.ids[i][0]);if(o>=0)n2[o]=n2[i];n2[i]=v}}
  const e=F(n2,c2);if(e<=b||R()<Math.exp((b-e)/T)){n=n2;c=c2;b=e;if(b<B.b)B={b,n:[...n],c:[...c]}}}
 parentPort.postMessage({...B,it})}
