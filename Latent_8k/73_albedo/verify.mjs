// node verify.mjs [file=intro.html] : loads the release by file URL, drives the menu, plays it through on a fast display clock, replays it.
// It also delays the start-up test like a slower GPU would and checks that a lower resolution is offered
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import assert from 'node:assert/strict'
import {statSync} from 'node:fs'
const file=new URL(process.argv[2]||'intro.html',import.meta.url),quick=process.argv[3]=='start'
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu'],protocolTimeout:180000})
try{
 const page=await browser.newPage(),errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
 page.on('request',r=>{if(!/^(file|data|blob):/.test(r.url()))errors.push('network '+r.url())})
 // after FAST is set, the display clock runs six times faster, so that the whole show takes twenty seconds
 await page.evaluateOnNewDocument(()=>{
  const real=performance.now.bind(performance),raf=requestAnimationFrame.bind(window),warp=t=>window.FAST?FAST+(t-FAST)*6:t
  performance.now=()=>warp(real());window.requestAnimationFrame=f=>raf(t=>f(warp(t)));window.speed=()=>{FAST=real()}
  const read=WebGL2RenderingContext.prototype.readPixels,wait=+new URLSearchParams(location.search).get('wait')
  if(wait)WebGL2RenderingContext.prototype.readPixels=function(...x){read.apply(this,x);const t=real();while(real()-t<wait);}
  window.stats={starts:0,draws:0,peak:0,invalid:0,glerrors:0,captions:[]}
  const a=AudioBufferSourceNode.prototype,start=a.start
  a.start=function(...x){
   stats.starts++;stats.seconds=this.buffer.duration;stats.rate=this.buffer.sampleRate
   for(let c=0;c<2;c++)for(const v of this.buffer.getChannelData(c))Number.isFinite(v)?stats.peak=Math.max(stats.peak,Math.abs(v)):stats.invalid++
   return start.apply(this,x)
  }
  const g=WebGL2RenderingContext.prototype,draw=g.drawArrays
  g.drawArrays=function(...x){draw.apply(this,x);if(this.getParameter(this.FRAMEBUFFER_BINDING)===null){stats.draws++;if(stats.draws%20==1&&this.getError())stats.glerrors++;const c=P.innerText.replace(/\s+/g,' ');if(stats.captions.at(-1)!=c)stats.captions.push(c)}}
 })
 const t0=Date.now()
 await page.goto(file.href)
 await page.waitForFunction(()=>document.body.innerText.includes('CLICK'),{timeout:120000})
 console.log('size',statSync(file).size,'start-up',Date.now()-t0,'ms')
 if(!quick){
 const label=()=>page.$eval('#P',p=>p.innerText.match(/\d+p/)[0])
 console.log('offered',await label())
 for(let i=0;i<5;i++)await page.keyboard.press('ArrowLeft')
 assert.equal(await label(),'540p')
 for(const h of [720,900,1080,1440,2160,2160]){await page.keyboard.press('ArrowRight');assert.equal(await label(),h+'p')}
 for(let i=0;i<3;i++)await page.keyboard.press('ArrowLeft')
 await page.evaluate(()=>{speed();stats.draws=0})
 await page.click('#P')
 await page.waitForFunction(()=>stats.draws>5)
 assert.equal(await page.$eval('#C',c=>c.width),1600)
 await page.waitForFunction(()=>P.innerText.includes('CLICK'),{timeout:60000})
 const s=await page.evaluate(()=>stats);console.log(s)
 assert.equal(s.seconds,120);assert.equal(s.invalid+s.glerrors,0);assert(s.peak>.4&&s.peak<1)
 await page.click('#P');await page.waitForFunction(n=>stats.draws>n+20,{},s.draws)
 assert.equal(await page.evaluate(()=>stats.starts),2);console.log('replay ok')
 }
 for(const wait of quick?[]:[25,120]){
  await page.goto(file.href+'?wait='+wait);await page.waitForFunction(()=>document.body.innerText.includes('CLICK'),{timeout:120000})
  const h=parseInt(await page.$eval('#P',p=>p.innerText.match(/\d+p/)[0]));console.log('test frame',wait,'ms slower: offered',h+'p');assert(wait>99?h==540:h<1440&&h>540)
 }
 assert.deepEqual(errors,[]);console.log('OK')
}finally{await browser.close()}
