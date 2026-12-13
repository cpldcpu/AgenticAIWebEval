// Replay the route tapes against the packed release in Edge with a fixed clock.
// Every room must end in ROOM CLEAR. Screenshots go to media/.
import {tapes} from './route.mjs'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createRequire} from 'node:module'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const puppeteer=createRequire(new URL('../../Latent_8k/tools/package.json',import.meta.url))('puppeteer-core')
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true})
// room index -> [tape step, screenshot name]
const shots={1:[150,'first_take'],3:[250,'wrong_note'],5:[205,'elevator'],6:[[230,'chord'],[150,'rewind']],7:[745,'stage_dive'],9:[200,'relay'],11:[[880,'full_mix'],[0,'']]}
try{
 const p=await browser.newPage()
 await p.setViewport({width:1280,height:720})
 p.on('pageerror',e=>{console.error(e);process.exitCode=1})
 await p.evaluateOnNewDocument(()=>{
  localStorage.clear()
  let frame=0
  window.requestAnimationFrame=f=>window.tick=f
  const ctx=CanvasRenderingContext2D.prototype
  for(const name of['fill','stroke','fillText','fillRect','drawImage']){
   const draw=ctx[name]
   ctx[name]=function(...a){if(name=='fillText')window.words.push(a[0]);if(!window.skip||this.canvas.width!=1280||this.canvas.height!=720)return draw.apply(this,a)}
  }
  window.step=(draw=true)=>{window.words=[];window.skip=!draw;window.tick(++frame*1000/60);return window.words.join(' ')}
  window.key=(code,down)=>window[down?'onkeydown':'onkeyup']({code,preventDefault(){}})
 })
 await p.goto(new URL('game.html',import.meta.url).href)
 await p.waitForFunction(()=>!!window.tick,{polling:100,timeout:5000})
 await p.evaluate(()=>{for(let i=0;i<90;i++)step(i==89)})
 await p.screenshot({path:'media/title.png'})
 // pause screen once
 await p.evaluate(()=>{key('Space',1);key('Space',0);step();key('KeyP',1);key('KeyP',0)})
 assert.match(await p.evaluate(()=>step()),/PAUSED/)
 await p.evaluate(()=>{key('KeyP',1);key('KeyP',0);step()})
 for(let i=0;i<tapes.length;i++){
  if(i)await p.evaluate(()=>{for(let k=0;k<25;k++)step(false);key('Space',1);key('Space',0);step(false)})
  let want=shots[i]||[];if(want.length&&!Array.isArray(want[0]))want=[want]
  const caps=await p.evaluate((tape,want)=>{
   const caps={},held={ArrowLeft:0,ArrowRight:0,Space:0}
   let n=0
   for(const t of tape){
    if(t=='C'){key('KeyC',1);key('KeyC',0);continue}
    const st={ArrowLeft:t&1,ArrowRight:t&2,Space:t&4}
    for(const k in st)if(!!st[k]!=!!held[k]){key(k,!!st[k]);held[k]=st[k]}
    const w=want.find(x=>x[0]==n)
    step(!!w)
    if(w&&w[1])caps[w[1]]=document.querySelector('canvas').toDataURL()
    n++
   }
   for(const k in held)if(held[k])key(k,0)
   return caps
  },tapes[i],want)
  for(const k in caps)fs.writeFileSync('media/'+k+'.png',Buffer.from(caps[k].split(',')[1],'base64'))
  const words=await p.evaluate(()=>{let w;for(let k=0;k<30;k++)w=step(k==29);return w})
  assert.match(words,/ROOM CLEAR/,'room '+(i+1))
  console.log('room',i+1,'clear in Edge')
  if(i==1)await p.screenshot({path:'media/clear.png'})
 }
 await p.evaluate(()=>{key('Space',1);key('Space',0);for(let k=0;k<40;k++)step(k==39)})
 assert.match(await p.evaluate(()=>step()),/MASTER TAPE COMPLETE/)
 await p.screenshot({path:'media/end.png'})
 await p.evaluate(()=>{key('Space',1);key('Space',0)})
 assert.match(await p.evaluate(()=>step()),/OVERDUB/)
 console.log('all rooms clear, end screen and replay ok')
}finally{await browser.close()}
