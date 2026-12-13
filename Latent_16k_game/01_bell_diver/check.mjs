import {tape} from './route.mjs'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
import {createRequire} from 'node:module'
const puppeteer=createRequire(new URL('../../Latent_8k/tools/package.json',import.meta.url))('puppeteer-core')
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true})
try{
const p=await browser.newPage()
await p.setViewport({width:1280,height:720})
p.on('pageerror',e=>{console.error(e);process.exitCode=1})
await p.evaluateOnNewDocument(()=>{
 let frame=0
 window.requestAnimationFrame=f=>window.tick=f
 const ctx=CanvasRenderingContext2D.prototype
 for(const name of ['stroke','fill','fillText','fillRect']){
 const draw=ctx[name]
 ctx[name]=function(...args){
 if(name=='fillText')window.words.push(args[0])
 if(!window.skip)draw.apply(this,args)
 }
 }
 window.step=(draw=true)=>{
 window.words=[];window.skip=!draw
 window.tick(++frame*1000/60)
 return window.words.join(' ')
 }
})
await p.goto(new URL('game.html',import.meta.url).href)
await p.waitForFunction(()=>!!window.tick,{polling:100,timeout:4000})
const snap=name=>p.screenshot({path:'media/'+name+'.png'})
await p.evaluate(()=>{for(let i=0;i<42;i++)step(i==41)})
await snap('title')
for(let k=0;k<3;k++){
 await p.keyboard.press('Space')
 if(!k){
 await p.keyboard.press('p')
 assert.match(await p.evaluate(()=>step()),/PAUSED/)
 await p.keyboard.press('p')
 }
 const result=await p.evaluate((route,k)=>{
 let capture
 for(let i=0;i<route.length;i++){
 const frame=route[i]
 for(let j=0;j<4;j++)window[frame[j]?'onkeydown':'onkeyup']({code:'Key'+'ADWS'[j]})
 if(frame[4]){onkeydown({code:'Space',preventDefault(){}});onkeyup({code:'Space'})}
 const draw=i==[78,312,107][k]
 step(draw)
 if(draw)capture=document.querySelector('canvas').toDataURL()
 }
 return [step(),capture]
 },tape[k],k)
 console.log(result[0])
 assert.match(result[0],k==2?/ALL 12 HOME/:/SAFE ASHORE/)
 const fs=await import('node:fs')
 fs.writeFileSync('media/'+['dive','current','angler'][k]+'.png',Buffer.from(result[1].split(',')[1],'base64'))
}
await p.evaluate(()=>{for(let i=0;i<211;i++)step(i==210)})
await snap('home')
await p.keyboard.press('Space')
assert.match(await p.evaluate(()=>step()),/NURSERY/)
}finally{await browser.close()}
