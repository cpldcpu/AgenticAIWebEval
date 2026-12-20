import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import assert from 'node:assert/strict'
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu']})
try{
 const page=await browser.newPage(),errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
 await page.evaluateOnNewDocument(()=>{
  window.stats={starts:0,draws:0,peak:0,invalid:0,silence:0,errors:0}
  const a=AudioBufferSourceNode.prototype,start=a.start
  a.start=function(...args){
   stats.starts++
   stats.length=this.buffer.length
   for(let c=0;c<2;c++)for(const v of this.buffer.getChannelData(c).subarray(92*48000,95*48000))stats.silence=Math.max(stats.silence,Math.abs(v))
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
 await page.waitForFunction(()=>document.body.innerText.includes('CLICK'),{timeout:60000})
 await page.click('#P')
 await page.waitForFunction(()=>stats.draws>5)
 await page.waitForSelector('#P',{timeout:160000})
 const first=await page.evaluate(()=>stats)
 console.log(first)
 assert.equal(first.length,6720000)
 assert.equal(first.invalid+first.errors+first.silence,0)
 assert(first.peak>.4&&first.peak<1)
 await page.click('#P')
 await page.waitForFunction(n=>stats.starts===2&&stats.draws>n+4,{},first.draws)
 assert.deepEqual(errors,[])
 console.log('Replay OK')
}finally{await browser.close()}
