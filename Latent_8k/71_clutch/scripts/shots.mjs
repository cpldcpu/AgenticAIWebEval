// node 71_clutch/scripts/shots.mjs out.jpg "t1,t2,..." [width] [columns]   stills of dev.html without rendering the soundtrack
import puppeteer from '../../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {writeFileSync} from 'node:fs'
const [,,out,ts,w=640,cols=4]=process.argv,W=+w,H=W*9/16,times=ts.split(',').map(Number)
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu']})
try{
 const page=await browser.newPage()
 page.on('pageerror',e=>console.log('pageerror',e.message))
 page.on('console',m=>console.log(m.text().slice(0,1500)))
 await page.evaluateOnNewDocument(()=>{window.CAP=1;window.NOAUD=1})
 await page.goto(new URL('../dev.html',import.meta.url).href)
 await page.waitForFunction(()=>window.fr,{timeout:50000})
 const r=await page.evaluate((times,W,H,cols)=>{
  const c=document.createElement('canvas'),x=c.getContext('2d'),px=new Uint8Array(4);let ms=[]
  c.width=W*Math.min(cols,times.length);c.height=H*Math.ceil(times.length/cols)
  times.forEach((t,i)=>{fr(t);gl.readPixels(0,0,1,1,6408,5121,px);const a=performance.now();fr(t);gl.readPixels(0,0,1,1,6408,5121,px);ms.push(t+':'+(performance.now()-a).toFixed(1))
   x.drawImage(cv,i%cols*W,(i/cols|0)*H,W,H);x.fillStyle='#fff';x.font='14px Arial';if(cols>1)x.fillText(t,i%cols*W+6,(i/cols|0)*H+16)})
  return [c.toDataURL('image/jpeg',.92),ms.join('  ')]
 },times,W,H,+cols)
 writeFileSync(out,Buffer.from(r[0].split(',')[1],'base64'));console.log('ms/frame 1080p',r[1])
}finally{await browser.close()}
