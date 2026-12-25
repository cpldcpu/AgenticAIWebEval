// node motion.mjs  -> mean change per colour value (0-255) between consecutive frames, and real frame cost
import path from 'node:path'
import {pathToFileURL,fileURLToPath} from 'node:url'
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
const dir=path.dirname(fileURLToPath(import.meta.url))
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:'new',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']})
const page=await browser.newPage()
await page.evaluateOnNewDocument(()=>{window.CAP=1})
await page.goto(pathToFileURL(path.join(dir,'dev.html')).href)
await page.waitForFunction(()=>window.fr,{timeout:60000})
console.log((await page.evaluate(()=>{
 const n=1920*1080*4,out=[],grab=t=>{fr(t);const a=new Uint8Array(n);gl.readPixels(0,0,1920,1080,6408,5121,a);return a}
 for(const t of[7,12,18,19.4,25,32,40,52,57.8,65,72,82,92,100,105,112]){
  const a=grab(t),b=grab(t+1/60);let d=0,big=0
  for(let i=0;i<n;i+=4){const v=Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2]);d+=v;big+=v>90}
  const s=performance.now();for(let i=0;i<40;i++)fr(t+i/60);gl.readPixels(0,0,1,1,6408,5121,new Uint8Array(4))
  out.push(`t=${t}: change ${(d/n*4/3).toFixed(2)}, repainted ${(big/n*400).toFixed(1)} %, ${((performance.now()-s)/40).toFixed(2)} ms/frame`)
 }
 return out
})).join('\n'))
await browser.close()
