// node verify.mjs [file=intro.html] : loads the release by file URL, starts it at each of the three sizes, plays it through on a clock
// that runs six times faster, and checks the captions, the sound, the graphics errors and that the page comes back to its menu
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import assert from 'node:assert/strict'
import {statSync} from 'node:fs'
const name=process.argv[2]||'intro.html',web=name.startsWith('http'),url=web?name:new URL(name,import.meta.url).href
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu'],protocolTimeout:180000})
try{
 const page=await browser.newPage(),errors=[];let loads=0
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
 page.on('request',r=>{if(!web&&!/^(file|data|blob|about):/.test(r.url()))errors.push('network '+r.url())})
 page.on('load',()=>loads++)
 await page.evaluateOnNewDocument(()=>{
  const real=performance.now.bind(performance),raf=requestAnimationFrame.bind(window),warp=t=>window.FAST?FAST+(t-FAST)*6:t
  performance.now=()=>warp(real());window.requestAnimationFrame=f=>raf(t=>f(warp(t)))
  window.stats={draws:0,glerrors:0,captions:[]}
  const a=AudioBufferSourceNode.prototype,start=a.start
  a.start=function(...x){
   stats.seconds=this.buffer.duration;stats.peak=stats.invalid=0
   for(let c=0;c<2;c++)for(const v of this.buffer.getChannelData(c))Number.isFinite(v)?stats.peak=Math.max(stats.peak,Math.abs(v)):stats.invalid++
   window.FAST=real();return start.apply(this,x)
  }
  const g=WebGL2RenderingContext.prototype,draw=g.drawArrays
  g.drawArrays=function(...x){
   draw.apply(this,x)
   if(this.getParameter(this.FRAMEBUFFER_BINDING)!==null)return
   stats.draws++
   if(stats.draws%20==1&&this.getError())stats.glerrors++
   const c=P.innerText.replace(/\s+/g,' ')
   if(stats.captions.at(-1)!=c)stats.captions.push(c)
  }
 })
 if(!web)console.log('size',statSync(new URL(url)).size)
 for(const [i,w] of [[0,1280],[1,1920],[2,2560]]){
  await page.goto('about:blank');await page.goto(url);await page.waitForSelector('a')
  await (await page.$$('a'))[i].click();const t0=Date.now()
  await page.waitForFunction(()=>stats.draws>5,{timeout:120000});console.log(w,'started after',Date.now()-t0,'ms')
  assert.equal(await page.$eval('#C',c=>c.width),w)
 }
 let s;const n=loads,poll=setInterval(()=>page.evaluate(()=>stats).then(x=>{if(x.draws>5)s=x},()=>{}),200)
 while(loads==n)await new Promise(r=>setTimeout(r,200))
 clearInterval(poll);console.log(s)
 assert.deepEqual(s.captions.filter(c=>c!='GROWING'),['LATEWOOD','CLAUDE OPUS 5.6 LATENT 2026'])
 assert.equal(s.seconds,120);assert.equal(s.invalid+s.glerrors,0);assert(s.peak>.3&&s.peak<1)
 await page.waitForSelector('a');assert.deepEqual(errors,[]);console.log('back at the menu, OK')
}finally{await browser.close()}
