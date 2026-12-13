// Run from the repository root after installing the shared tools.
import {createRequire} from 'node:module';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const puppeteer=createRequire(new URL('../tools/build.mjs',import.meta.url))('puppeteer-core');
const file=new URL('intro.html',import.meta.url);
const browser=await puppeteer.launch({
  executablePath:process.env.BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  args:['--enable-gpu','--mute-audio','--ignore-gpu-blocklist','--use-angle=d3d11']
});
try {
  const page=await browser.newPage();
  await page.evaluateOnNewDocument(()=>{
    const put=CanvasRenderingContext2D.prototype.putImageData;
    CanvasRenderingContext2D.prototype.putImageData=function(image,...rest){
      window.raw=Array.from(image.data.filter((_,i)=>!(i%4)));
      return put.call(this,image,...rest);
    };
    const uniform=WebGL2RenderingContext.prototype.uniform4f;
    WebGL2RenderingContext.prototype.uniform4f=function(u,x,y,t,n){
      window.count=n;
      return uniform.call(this,u,x,y,t,n);
    };
  });
  await page.goto(file.href);
  await page.waitForFunction(()=>document.body.innerText.includes('CLICK'));
  const [size,actual]=await page.evaluate(()=>[window.count,window.raw]);
  const expected=readFileSync(file);
  assert.equal(size,expected.length);
  assert(size<=8192);
  assert.deepEqual(Buffer.from(actual.slice(0,size)),expected);
  console.log(size,'bytes match');
} finally { await browser.close(); }
