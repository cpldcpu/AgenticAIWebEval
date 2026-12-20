import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu']})
try{
 const page=await browser.newPage(),errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
 await page.evaluateOnNewDocument(()=>{
  window.stats={starts:0,draws:0,peak:0,invalid:0,errors:0}
  const a=AudioBufferSourceNode.prototype,start=a.start
  a.start=function(...args){
   stats.starts++
   stats.length=this.buffer.length
   stats.duration=this.buffer.duration
   stats.coda=this.buffer.getChannelData(0).subarray(105*32000,115*32000).some(v=>Math.abs(v)>.04)

   for(let c=0;c<2;c++)for(const v of this.buffer.getChannelData(c)){
    if(!Number.isFinite(v))stats.invalid++
    else stats.peak=Math.max(stats.peak,Math.abs(v))
   }
   return start.apply(this,args)
  }
  const g=WebGL2RenderingContext.prototype,draw=g.drawArrays
  g.drawArrays=function(...args){
   draw.apply(this,args)
   if(this.getParameter(this.FRAMEBUFFER_BINDING)===null){
    stats.draws++
    if(this.getError())stats.errors++
   }
  }
 })
 await page.goto(new URL('intro.html',import.meta.url).href)
 await page.waitForFunction(()=>document.body.innerText.includes('CLICK'),{timeout:120000})
 const label=()=>page.$eval('#P',p=>p.innerText.match(/\d+p/)[0])
 assert.equal(await label(),'2160p')
 await page.screenshot({path:fileURLToPath(new URL('media/title.jpg',import.meta.url)),quality:94})
 for(const h of [1440,1080,900,720,540,360,360]){
   await page.keyboard.press('ArrowLeft')
   assert.equal(await label(),h+'p')
 }
 await page.click('#P b:last-child')
 assert.equal(await label(),'540p')
 await page.click('#P b:first-child')
 assert.equal(await label(),'360p')
 for(let i=0;i<7;i++)await page.keyboard.press('ArrowRight')
 assert.equal(await label(),'2160p')
 await page.click('#P')
 await page.waitForFunction(()=>stats.draws>5)
 assert.equal(await page.$eval('#C',c=>c.width),3840)
 await page.waitForSelector('#P',{timeout:190000})
 const first=await page.evaluate(()=>stats)
 console.log(first)
 assert.equal(first.length,3840000)
 assert.equal(first.duration,120)
 assert(first.coda)
 assert.equal(first.invalid+first.errors,0)
 assert(first.peak>.4&&first.peak<1)
 await page.keyboard.press('ArrowLeft')
 assert.equal(await label(),'1440p')
 await page.click('#P')
 await page.waitForFunction(n=>stats.starts===2&&stats.draws>n+4,{},first.draws)
 assert.equal(await page.$eval('#C',c=>c.width),2560)
 assert.deepEqual(errors,[])
 console.log('Replay OK')
}finally{await browser.close()}

