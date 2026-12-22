import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {writeFileSync} from 'node:fs'
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu']})
try{
const page=await browser.newPage()
page.on('pageerror',console.error)
page.on('console',m=>console.log(m.text()))
await page.evaluateOnNewDocument(()=>window.CAP=1)
await page.goto(new URL('dev.html',import.meta.url).href)
await page.waitForFunction(()=>window.fr,{timeout:120000})
const images=await page.evaluate(()=>{
 const canvas=document.createElement('canvas'),x=canvas.getContext('2d')
 canvas.width=1920;canvas.height=1080
 let stills={}
 ;[4,12,19,26,34,44,50,59,68,74,81,88,97,103,110,115].forEach((t,i)=>{
  fr(t)
  x.drawImage(cv,i%4*480,(i>>2)*270,480,270)
  if([12,34,68,88,110].includes(t))stills['hero_'+t]=cv.toDataURL()
 })
 const sheet=canvas.toDataURL('image/jpeg',.94)
 canvas.width=400;canvas.height=300
 fr(34);x.drawImage(cv,-67,0,534,300)
 return {...stills,contact_sheet:sheet,pouet_400x300:canvas.toDataURL('image/jpeg',.95)}
})
for(const [key,data] of Object.entries(images))writeFileSync(new URL('media/'+key+(key.startsWith('hero')?'.png':'.jpg'),import.meta.url),Buffer.from(data.split(',')[1],'base64'))
}finally{await browser.close()}


