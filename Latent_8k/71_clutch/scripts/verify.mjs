// node 71_clutch/scripts/verify.mjs   plays the packed intro.html to the end and starts a replay.
// The audio clock seen by the page runs four times too fast, so the whole show takes about half a minute.
import puppeteer from '../../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import assert from 'node:assert/strict'
import {statSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
const file=new URL('../intro.html',import.meta.url),size=statSync(file).size
assert(size<=8192,'size '+size)
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu','--mute-audio','--window-size=1920,1080']})
try{
 const page=await browser.newPage(),errors=[],requests=[]
 await page.setViewport({width:1920,height:1080})
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(['error','warn'].includes(m.type()))errors.push(m.text())})
 page.on('request',r=>requests.push(r.url().slice(0,40)))
 await page.evaluateOnNewDocument(()=>{
  window.stats={starts:0,draws:0,gl:0,nan:0,peak:0}
  const g=Object.getOwnPropertyDescriptor(BaseAudioContext.prototype,'currentTime').get
  Object.defineProperty(AudioContext.prototype,'currentTime',{get(){return g.call(this)*4}})
  const a=AudioBufferSourceNode.prototype,s=a.start
  a.start=function(){stats.starts++;stats.length=this.buffer.duration
   for(let c=0;c<2;c++)for(const v of this.buffer.getChannelData(c)){if(v!==v)stats.nan++;stats.peak=Math.max(stats.peak,Math.abs(v))}
   return s.apply(this,arguments)}
  const p=WebGL2RenderingContext.prototype,d=p.drawArrays
  p.drawArrays=function(){d.apply(this,arguments);if(this.getError())stats.gl++;if(!this.getParameter(this.FRAMEBUFFER_BINDING))stats.draws++}
 })
 const t0=Date.now()
 await page.goto(file.href)
 await page.waitForFunction(()=>/CLICK/.test(document.body.innerText),{timeout:60000})
 console.log('size',size,'ready after',Date.now()-t0,'ms')
 await new Promise(r=>setTimeout(r,300))
 await page.screenshot({path:fileURLToPath(new URL('../media/title.jpg',import.meta.url)),quality:92})
 await page.mouse.click(900,500)
 await page.waitForFunction(()=>stats.draws>5&&!document.querySelector('#P'))
 await page.waitForSelector('#P',{timeout:60000})
 const s=await page.evaluate(()=>stats);console.log(s)
 assert.equal(s.nan+s.gl,0);assert(s.peak>.4&&s.peak<1)
 await page.mouse.click(900,500)
 await page.waitForFunction(n=>stats.starts===2&&stats.draws>n+5,{},s.draws)
 assert.deepEqual(errors,[]);assert.equal(requests.filter(u=>/^http/.test(u)).length,0)
 console.log('ending, title and replay OK, no errors, no network')
}finally{await browser.close()}
