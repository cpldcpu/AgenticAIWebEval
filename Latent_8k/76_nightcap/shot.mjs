// node shot.mjs out.jpg t1,t2,... [w=1280] [cols=2] [warm=40] [script] : stills with warm-up, as one sheet
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {writeFileSync} from 'node:fs'
const [,,out,ts,w=1280,cols=2,warm=40,js='']=process.argv,h=w*9/16
const b=await puppeteer.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu'],protocolTimeout:180000})
try{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()=='error')console.log(m.text().slice(0,1500))})
await p.evaluateOnNewDocument((w,h)=>{window.CAP=1;CAPW=w;CAPH=h},+w,h)
const t0=Date.now();await p.goto(new URL('dev.html',import.meta.url).href);await p.waitForFunction(()=>window.fr,{timeout:120000})
if(js)await p.evaluate(js);const r=await p.evaluate((ts,cols,warm)=>{const W=cv.width,H=cv.height,c=document.createElement('canvas'),x=c.getContext('2d'),z=new Uint8Array(4),ms=[];cols=Math.min(cols,ts.length);c.width=W*cols;c.height=H*Math.ceil(ts.length/cols)
 ts.forEach((t,i)=>{fr(Math.max(0,t-warm/60));gl.readPixels(0,0,1,1,6408,5121,z);const s=performance.now();for(let k=warm-1;k>=0;k--){fr(Math.max(0,t-k/60));gl.readPixels(0,0,1,1,6408,5121,z)}ms.push(((performance.now()-s)/warm).toFixed(1));x.drawImage(cv,i%cols*W,(i/cols|0)*H)})
 return [c.toDataURL('image/jpeg',.92),ms.join(' ')]},ts.split(',').map(Number),+cols,+warm)
writeFileSync(out,Buffer.from(r[0].split(',')[1],'base64'));console.log('start+render',Date.now()-t0,'ms; per frame',r[1])
}finally{await b.close()}
