// node 66_lamplighter/media.mjs -> media/contact_sheet.jpg, hero_*.png, pouet_400x300.jpg from dev.html
// Ten frames are played before each still so the bounce light has settled.
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {writeFileSync} from 'node:fs'
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',protocolTimeout:600000,args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']})
try{
const page=await browser.newPage()
page.on('pageerror',console.error)
page.on('console',m=>console.log(m.text()))
await page.evaluateOnNewDocument(()=>window.CAP=1)
await page.goto(new URL('dev.html',import.meta.url).href)
await page.waitForFunction(()=>window.fr,{timeout:120000})
const images=await page.evaluate(()=>{
 const at=t=>{for(let j=10;j>=0;j--)fr(t-j/60)},c=document.createElement('canvas'),x=c.getContext('2d'),out={}
 c.width=1920;c.height=1080
 ;[2,14,16.6,17.8,21,28.5,34,36,45,57,62.5,66.2,77,82,84.5,88].forEach((t,i)=>{at(t);x.drawImage(cv,i%4*480,(i>>2)*270,480,270)})
 out.contact_sheet=c.toDataURL('image/jpeg',.94)
 for(const t of [17,28.5,36,62.5,82]){at(t);out['hero_'+Math.floor(t)]=cv.toDataURL()}
 c.width=400;c.height=300
 at(62.5);x.drawImage(cv,-67,0,534,300)
 out.pouet_400x300=c.toDataURL('image/jpeg',.95)
 return out
})
for(const [key,data] of Object.entries(images))writeFileSync(new URL('media/'+key+(key.startsWith('hero')?'.png':'.jpg'),import.meta.url),Buffer.from(data.split(',')[1],'base64'))
}finally{await browser.close()}
