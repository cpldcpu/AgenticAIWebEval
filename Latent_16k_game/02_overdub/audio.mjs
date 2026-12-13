// Render the game's real audio offline in Edge and print levels: no ears needed for a sanity check.
// Title music for 16 s (all parts), then room 1 waiting (muffled) and rolling with no echoes.
// Writes overdub_audio.wav to the system temp folder (or WAV=path).
import fs from 'node:fs'
import os from 'node:os'
import {fileURLToPath} from 'node:url'
import {createRequire} from 'node:module'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const puppeteer=createRequire(new URL('../../Latent_8k/tools/package.json',import.meta.url))('puppeteer-core')
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true})
const SR=44100,SEC=26
try{
 const p=await browser.newPage()
 p.on('pageerror',e=>{console.error(e);process.exitCode=1})
 await p.evaluateOnNewDocument((SR,SEC)=>{
  let frame=0
  window.T=0
  window.AudioContext=class extends OfflineAudioContext{constructor(){super(2,SR*SEC,SR);window.ctx=this}get currentTime(){return window.T}resume(){return Promise.resolve()}}
  window.requestAnimationFrame=f=>window.tick=f
  window.step=()=>{window.T=++frame/60;window.tick(frame*1000/60)}
  window.key=(code)=>{onkeydown({code,preventDefault(){}});onkeyup({code})}
 },SR,SEC)
 await p.goto(new URL('game.html',import.meta.url).href)
 await p.waitForFunction(()=>!!window.tick)
 const data=await p.evaluate(async()=>{
  key('ArrowRight')                                // starts audio on the title
  for(let i=0;i<60*16;i++)step()
  key('Space')                                     // room 1, tape waiting
  for(let i=0;i<60*4;i++)step()
  onkeydown({code:'ArrowRight',preventDefault(){}})  // roll
  for(let i=0;i<60*5.5;i++)step()
  const b=await ctx.startRendering()
  return [Array.from(b.getChannelData(0)),Array.from(b.getChannelData(1))]
 })
 const [l,r]=data,n=l.length
 let peak=0,clip=0
 for(let i=0;i<n;i++){const a=max(abs(l[i]),abs(r[i]));peak=max(peak,a);if(a>.99)clip++}
 function max(a,b){return a>b?a:b}function abs(a){return a<0?-a:a}
 const db=x=>(20*Math.log10(x+1e-9)).toFixed(1)
 for(let s=0;s<SEC;s+=2){let e=0,m=0;for(let i=s*SR;i<(s+2)*SR&&i<n;i++){e+=l[i]*l[i]+r[i]*r[i];m=max(m,abs(l[i]))}
  console.log(String(s).padStart(2)+'s  rms '+db(Math.sqrt(e/(4*SR)))+' dB  peak '+db(m)+' dB  '+(s<16?'title':s<20?'room 1 waiting':'room 1 rolling'))}
 console.log('peak',db(peak),'dB  clipped samples',clip)
 // 16-bit WAV for listening
 const buf=Buffer.alloc(44+n*4)
 buf.write('RIFF',0);buf.writeUInt32LE(36+n*4,4);buf.write('WAVEfmt ',8);buf.writeUInt32LE(16,16);buf.writeUInt16LE(1,20);buf.writeUInt16LE(2,22)
 buf.writeUInt32LE(SR,24);buf.writeUInt32LE(SR*4,28);buf.writeUInt16LE(4,32);buf.writeUInt16LE(16,34);buf.write('data',36);buf.writeUInt32LE(n*4,40)
 for(let i=0;i<n;i++){buf.writeInt16LE(Math.max(-1,Math.min(1,l[i]))*32767|0,44+i*4);buf.writeInt16LE(Math.max(-1,Math.min(1,r[i]))*32767|0,46+i*4)}
 const wav=process.env.WAV||os.tmpdir()+'/overdub_audio.wav';fs.writeFileSync(wav,buf);console.log('wrote',wav)
}finally{await browser.close()}
