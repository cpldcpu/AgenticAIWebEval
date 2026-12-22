// node 71_clutch/scripts/media.mjs   contact sheet, hero stills and the 400x300 screenshot, from dev.html
import puppeteer from '../../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {writeFileSync} from 'node:fs'
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu']})
try{
 const page=await browser.newPage()
 page.on('pageerror',e=>console.log(e.message));page.on('console',m=>console.log(m.text()))
 await page.evaluateOnNewDocument(()=>{window.CAP=1;window.NOAUD=1})
 await page.goto(new URL('../dev.html',import.meta.url).href)
 await page.waitForFunction(()=>window.fr,{timeout:60000})
 const images=await page.evaluate(()=>{
  const c=document.createElement('canvas'),x=c.getContext('2d'),o={}
  c.width=1920;c.height=1080
  ;[5,14.5,27.3,37.5,39.6,45,53,56.2,68,75.6,82.5,86.6,92,106.5,113.6,125.4].forEach((t,i)=>{fr(t);x.drawImage(cv,i%4*480,(i>>2)*270,480,270)})
  o['contact_sheet.jpg']=c.toDataURL('image/jpeg',.94)
  for(const [n,t] of [['clutch',14.5],['hatch',39.6],['hello',86.6],['lanterns',113.6],['planet',125.4]]){fr(t);n=='hatch'?o['hero_hatch.png']=cv.toDataURL():o['hero_'+n+'.jpg']=cv.toDataURL('image/jpeg',.94)}
  c.width=400;c.height=300;fr(39.6);x.drawImage(cv,240,0,1440,1080,0,0,400,300)
  o['pouet_400x300.jpg']=c.toDataURL('image/jpeg',.95)
  return o})
 for(const n in images)writeFileSync(new URL('../media/'+n,import.meta.url),Buffer.from(images[n].split(',')[1],'base64'))
}finally{await browser.close()}
