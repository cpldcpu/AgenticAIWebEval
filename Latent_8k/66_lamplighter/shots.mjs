// node shots.mjs <outdir> t1,t2,... [sheet]   frames are played in from 12 steps earlier so the bounce light has settled
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {writeFileSync} from 'node:fs'
const [,,out,ts,mode]=process.argv,sheet=mode==='sheet'
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',protocolTimeout:600000,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']})
try{
const page=await browser.newPage()
page.on('pageerror',e=>console.error(e.message))
page.on('console',m=>console.log(m.text()))
await page.evaluateOnNewDocument(()=>window.CAP=1)
const t0=Date.now()
await page.goto(new URL('dev.html',import.meta.url).href)
await page.waitForFunction(()=>window.fr,{timeout:120000})
console.log('init',Date.now()-t0,'ms')
const times=ts.split(',').map(Number)
const r=await page.evaluate((times,sheet)=>{
 const c=document.createElement('canvas'),x=c.getContext('2d'),res=[],ms=[];
 const px=new Uint8Array(4)
 c.width=1920;c.height=270*Math.ceil(times.length/4)
 times.forEach((t,i)=>{for(let j=10;j--;)fr(Math.max(0,t-j/60))
  gl.readPixels(0,0,1,1,6408,5121,px);const t0=performance.now();fr(t);gl.readPixels(0,0,1,1,6408,5121,px);ms.push((performance.now()-t0).toFixed(1))
  if(sheet)x.drawImage(cv,i%4*480,(i>>2)*270,480,270);else res.push([t,cv.toDataURL('image/png')])})
 if(sheet)res.push(['sheet',c.toDataURL('image/jpeg',.93)])
 return {res,ms}
},times,sheet)
console.log('ms/frame',r.ms.join(' '))
for(const [t,d] of r.res)writeFileSync(`${out}/${t}${sheet?'.jpg':'.png'}`,Buffer.from(d.split(',')[1],'base64'))
}finally{await browser.close()}
