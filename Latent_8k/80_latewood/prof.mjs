// node prof.mjs w t1 t2 ... : GPU time of every pass in ms (dev tool)
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {readFileSync} from 'node:fs'
const [,,w,...ts]=process.argv
const b=await puppeteer.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'],protocolTimeout:180000})
try{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message))
await p.evaluateOnNewDocument((w,s)=>{window.CAP=1;CAPW=w;CAPH=w*9/16;if(s)window.SHOTS=s},+w,process.env.ROWS?JSON.parse(readFileSync(process.env.ROWS,'utf8')):0)
await p.goto(new URL('dev.html',import.meta.url).href);await p.waitForFunction(()=>window.fr,{timeout:90000})
for(const t of ts){const r=await p.evaluate(async t=>{
 const e=gl.getExtension('EXT_disjoint_timer_query_webgl2');if(!e)return 'no timer'
 const z=new Uint8Array(4);for(let i=0;i<20;i++){fr(t+i/60);gl.readPixels(0,0,1,1,6408,5121,z)}
 const acc={};const N=8
 for(let k=0;k<N;k++){let qs=[],cur;window.tq=n=>{if(cur)gl.endQuery(e.TIME_ELAPSED_EXT);cur=0;if(n){cur=gl.createQuery();gl.beginQuery(e.TIME_ELAPSED_EXT,cur);qs.push([n,cur])}}
  fr(t+(20+k)/60);tq(0);window.tq=0;gl.readPixels(0,0,1,1,6408,5121,z)
  await new Promise(r=>setTimeout(r,60))
  for(const [n,q] of qs){for(let i=0;i<50&&!gl.getQueryParameter(q,gl.QUERY_RESULT_AVAILABLE);i++)await new Promise(r=>setTimeout(r,5));acc[n]=(acc[n]||0)+gl.getQueryParameter(q,gl.QUERY_RESULT)/1e6/N}}
 let tot=0;for(const n in acc)tot+=acc[n];return 'total '+tot.toFixed(2)+'\n'+Object.entries(acc).map(([n,v])=>n+' '+v.toFixed(2)).join('\n')},+t)
console.log('t',t,r)}
}finally{await b.close()}
