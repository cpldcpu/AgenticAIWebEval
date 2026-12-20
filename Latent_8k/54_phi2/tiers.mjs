// Exercise all quality settings in the packed file. No switches for WebGL.
import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
const puppeteer=createRequire(new URL('../tools/build.mjs',import.meta.url))('puppeteer-core');
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--mute-audio']});
try {
 for(const mode of process.env.SLOW?[-1]:[0,900,720,540,360,1080,1440,2160]){
  const page=await browser.newPage();
  const errors=[];
  // Inject a 90 ms cost only for the four benchmark readbacks.
  if(mode<0)await page.evaluateOnNewDocument(()=>{
    const p=WebGL2RenderingContext.prototype,read=p.readPixels;
    const now=performance.now.bind(performance);
    let offset=0;
    performance.now=()=>now()+offset;
    p.readPixels=function(x,y,w){
      if(w===1&&offset<360)offset+=90;
      return read.apply(this,arguments);
    };
  });
  page.on('pageerror',e=>errors.push(e.message));
  await page.evaluateOnNewDocument(()=>{
   let time=1;
   Object.defineProperty(AudioContext.prototype,'currentTime',{get:()=>time});
   const proto=WebGL2RenderingContext.prototype,viewport=proto.viewport;
   const ports=[];
   proto.viewport=function(x,y,w,h){ports.push([w,h]);return viewport.apply(this,arguments)};
   window.sample=async()=>{
    const sheet=document.createElement('canvas'),x=sheet.getContext('2d');
    sheet.width=1440;sheet.height=540;
    const timings=[];
    const gl=C.getContext('webgl2');
    // Wait for a new pair of viewports even when the limiter skips a refresh.
    const afterDraw=fn=>new Promise(resolve=>{
     const last=ports.length;
     requestAnimationFrame(function check(){
      if(ports.length===last)return requestAnimationFrame(check);
      fn();resolve();
     });
    });
    const sync=()=>gl.readPixels(0,0,1,1,6408,5121,new Uint8Array(4));
    let before=0;
    for(const [i,t] of [9,34,72,84,105,159].entries()){
     time=t+1;
     await afterDraw(()=>x.drawImage(C,i%3*480,Math.floor(i/3)*270,480,270));
     await afterDraw(sync);
     // Measure the time spent drawing on the GPU including a one-pixel readback.
     const draw=gl.drawArrays;
     let count=0;
     gl.drawArrays=function(){
      if(count++%2===0)before=performance.now();
      return draw.apply(this,arguments);
     };
     const times=[];
     for(let j=0;j<4;j++)await afterDraw(()=>{
      sync();times.push(performance.now()-before);
     });
     gl.drawArrays=draw;
     timings.push(+times.sort((a,b)=>a-b)[1].toFixed(2));
    }
    return {ports:ports.slice(-2),timings,error:gl.getError(),image:sheet.toDataURL('image/jpeg',.94).split(',')[1]};
   };
  });
  const url=new URL('intro.html',import.meta.url);
  if(mode>0)url.hash=mode;
  await page.goto(url.href);
  await page.waitForFunction(()=>document.body.innerText.includes('CLICK'),{timeout:120000});
  const label=await page.evaluate(()=>document.body.innerText);
  const height=Number(label.match(/(\d+)p/)[1]);
  if(mode>0)assert.equal(height,mode);
  if(mode<0)assert.equal(height,360);
  await page.mouse.click(100,100);
  await page.waitForFunction(()=>!document.getElementById('P0'));
  await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
  const r=await page.evaluate(()=>window.sample());
  console.log(mode||'auto',r.ports,r.timings,'ms');
  assert.equal(r.error,0); assert.deepEqual(errors,[]);
  // Jumping the test clock between shots deliberately simulates a slow
  // 32-frame window. Automatic mode should step down one level.
  const levels=[360,540,720,900,1080,1440,2160];
  const final=mode===0?levels[Math.max(0,levels.indexOf(height)-1)]:height;
  assert.deepEqual(r.ports,[[final*16/9,final],final>1080?[final*16/9,final]:[1920,1080]]);
  if(process.argv[2])writeFileSync(process.argv[2]+'/'+mode+'.jpg',Buffer.from(r.image,'base64'));
  await page.close();
 }
}finally{await browser.close()}
