// node media.mjs : contact sheet, hero stills (2560x1440) and the pouet thumbnail, from dev.html. Every still is warmed up for one second,
// because the picture is rebuilt over many frames
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {writeFileSync} from 'node:fs'
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu'],protocolTimeout:180000})
try{
 const page=await browser.newPage()
 page.on('pageerror',e=>console.error(e.message))
 await page.evaluateOnNewDocument(()=>{window.CAP=1;CAPW=2560;CAPH=1440})
 await page.goto(new URL('dev.html',import.meta.url).href)
 await page.waitForFunction(()=>window.fr,{timeout:120000})
 const images=await page.evaluate(()=>{
  const c=document.createElement('canvas'),x=c.getContext('2d'),z=new Uint8Array(4),out={}
  const show=t=>{for(let i=60;i>=0;i--){fr(Math.max(0,t-i/60));gl.readPixels(0,0,1,1,6408,5121,z)}}
  x.imageSmoothingQuality='high'
  c.width=1920;c.height=1080
  ;[5,8,14,23,37,40.3,43,46,54,65,71,74,87,95,106,119].forEach((t,i)=>{
   show(t);x.drawImage(cv,i%4*480,(i>>2)*270,480,270)
   if([37,43,46,71,87,106].includes(t))out['hero_'+t+'.jpg']=cv.toDataURL('image/jpeg',.95)
  })
  out['contact_sheet.jpg']=c.toDataURL('image/jpeg',.94)
  c.width=400;c.height=300;show(37);x.drawImage(cv,-20,0,534,300)
  out['pouet_400x300.jpg']=c.toDataURL('image/jpeg',.95)
  return out
 })
 for(const k in images)writeFileSync(new URL('media/'+k,import.meta.url),Buffer.from(images[k].split(',')[1],'base64'))
}finally{await browser.close()}
