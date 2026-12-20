// Play the actual file:// release, advancing only its audio clock for spot checks.
import { createRequire } from 'node:module';
import { statSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const puppeteer=createRequire(new URL('../tools/build.mjs',import.meta.url))('puppeteer-core');
const file=new URL('intro.html',import.meta.url);
const size=statSync(file).size;
console.log(size,'bytes');
assert(size<=8192);
const browser=await puppeteer.launch({
 executablePath:process.env.BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
 args:['--mute-audio']
});
try {
 const page=await browser.newPage();
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
 await page.evaluateOnNewDocument(()=>{
   let time=1;
   let issues=[];
   const start=AudioBufferSourceNode.prototype.start;
   AudioBufferSourceNode.prototype.start=function(){
     for(let i=0;i<2;i++){
       const channel=this.buffer.getChannelData(i);
       if(channel.length!==8380800)issues.push("duration");
       let peak=0;
       for(let j=0;j<channel.length;j++)peak=Math.max(peak,Math.abs(channel[j]));
       if(!(peak>.3&&peak<1))issues.push("audio peak or NaN");
     }
     return start.apply(this,arguments);
   };
   window.issues=issues;
   Object.defineProperty(AudioContext.prototype,'currentTime',{get:()=>time});
   const grid=document.createElement('canvas'),x=grid.getContext('2d',{willReadFrequently:true});
   grid.width=2400;
   grid.height=2430;
   const proto=WebGL2RenderingContext.prototype,draw=proto.drawArrays;
   let draws=0;
   proto.drawArrays=function(...args){draws++;return draw.apply(this,args)};
   window.inspect=async i=>{
     time=1+i+.5;
     const last=draws;
     await new Promise(r=>requestAnimationFrame(function capture(){
       if(draws===last)return requestAnimationFrame(capture);
       x.drawImage(C,i%10*240,Math.floor(i/10)*135,240,135);
       r();
     }));
     if(i===174)return grid.toDataURL('image/jpeg',.91);
   };
   window.finish=()=>time+=175;
 });
 await page.goto(file.href);
 await page.waitForFunction(()=>document.body.innerText.includes('CLICK'),{timeout:120000});
 const start=await page.evaluate(()=>document.body.innerText);
 console.log(start);
 if(process.argv[3])await page.screenshot({path:process.argv[3]});
 assert(start.includes('\u2190')&&start.includes('\u2192'));
 for(let i=0;i<6;i++)await page.keyboard.press('ArrowRight');
 assert.match(await page.evaluate(()=>P2.innerText),/2160p/);
 await page.keyboard.press('ArrowLeft');
 await page.keyboard.press('ArrowLeft');
 assert.match(await page.evaluate(()=>P2.innerText),/1080p/);
 await page.mouse.click(100,100);
 await page.waitForFunction(()=>!document.getElementById('P0'));
 await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
 for(let i=0;i<175;i++){
  const jpeg=await page.evaluate(i=>window.inspect(i),i);
  if(jpeg&&process.argv[2])writeFileSync(process.argv[2],Buffer.from(jpeg.split(',')[1],'base64'));
 }
 await page.evaluate(()=>window.finish());
 await page.waitForFunction(()=>document.body.innerText.includes('REPLAY'));
 await page.keyboard.press('ArrowRight');
 await page.mouse.click(100,100);
 await page.waitForFunction(()=>!document.getElementById('P0'));
 assert.equal(await page.evaluate(()=>C.height),1440);
 assert.deepEqual(errors,[]);
 assert.deepEqual(await page.evaluate(()=>window.issues),[]);
 assert.equal(await page.evaluate(()=>C.getContext("webgl2").getError()),0);
 console.log('Start, 175 frames, end card, replay OK');
} finally { await browser.close(); }
