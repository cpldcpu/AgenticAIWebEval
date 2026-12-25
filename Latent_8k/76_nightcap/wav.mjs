// node wav.mjs out.wav : writes the soundtrack, prints level and the strongest pitch classes of every two bars next to the chord
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {writeFileSync} from 'node:fs'
const b=await puppeteer.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu'],protocolTimeout:180000})
try{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message))
await p.evaluateOnNewDocument(()=>{window.CAP=window.AUD=1;CAPW=320;CAPH=180});const t0=Date.now()
await p.goto(new URL('dev.html',import.meta.url).href);await p.waitForFunction(()=>window.audio,{timeout:120000});console.log('init',Date.now()-t0)
const s=await p.evaluate(()=>{const n=audio.length,o=new Int16Array(n*2);let bad=0;for(let c=0;c<2;c++){const d=audio.getChannelData(c);for(let i=0;i<n;i++){if(!isFinite(d[i]))bad++;o[i*2+c]=Math.max(-1,Math.min(1,d[i]))*32767}}
 const u=new Uint8Array(o.buffer);let r='';for(let i=0;i<u.length;i+=32768)r+=String.fromCharCode(...u.subarray(i,i+32768));return [btoa(r),bad]})
const d=Buffer.from(s[0],'base64'),h=Buffer.alloc(44);h.write('RIFF');h.writeUInt32LE(36+d.length,4);h.write('WAVEfmt ',8);h.writeUInt32LE(16,16);h.writeUInt16LE(1,20);h.writeUInt16LE(2,22);h.writeUInt32LE(32000,24);h.writeUInt32LE(128000,28);h.writeUInt16LE(4,32);h.writeUInt16LE(16,34);h.write('data',36);h.writeUInt32LE(d.length,40)
writeFileSync(process.argv[2],Buffer.concat([h,d]));console.log('bad samples',s[1])
const x=new Int16Array(d.buffer,d.byteOffset,d.length/2),nm='C Db D Eb E F Gb G Ab A Bb B'.split(' ')
for(let j=0;j<36;j++){let e=Array(12).fill(0),q=0,a=(j*32e4/3|0)*2,n=106666;for(let i=0;i<n;i++)q+=x[a+i*2]**2
 for(let m=36;m<96;m++){const w=2*Math.PI*440*2**((m-69)/12)/32e3,c=2*Math.cos(w);let s1=0,s2=0;for(let i=0;i<n;i+=1){const v=x[a+i*2]*(.5-.5*Math.cos(2*Math.PI*i/n))+c*s1-s2;s2=s1;s1=v}e[m%12]+=Math.sqrt(Math.max(0,s1*s1+s2*s2-c*s1*s2))}
 const o=e.map((v,i)=>[v,nm[i]]).sort((a,b)=>b[0]-a[0]);process.stdout.write(`${String(j).padStart(2)} ${['F#m','D','A','E','F#m','D','Bm','E','D','E','C#m','F#m','Bm','D','E','E'][j%8+(j>15&&j<24||j>27)*8].padEnd(3)} rms ${(Math.sqrt(q/n)/32768).toFixed(3)} ${o.slice(0,5).map(v=>v[1]).join(' ')}${j%2?'\n':'   |  '}`)}
}finally{await b.close()}
