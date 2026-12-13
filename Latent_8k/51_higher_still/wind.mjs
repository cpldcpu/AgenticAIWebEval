// Camera-lock test. The test only changes the development shader in memory.
import {createRequire} from 'node:module';
import {writeFileSync} from 'node:fs';
const puppeteer=createRequire(new URL('../tools/build.mjs',import.meta.url))('puppeteer-core');
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--mute-audio']});
try {
 const page=await browser.newPage();
 await page.evaluateOnNewDocument(()=>{
  window.CAP=1;window.CAPW=640;window.CAPH=360;
  const shader=WebGL2RenderingContext.prototype.shaderSource;
  WebGL2RenderingContext.prototype.shaderSource=function(s,c){
    if(c.includes('sampler3D')) {
     const f=c.replace(/fract\(([a-zA-Z0-9]+)\/6\.\)/g,'.5');
     window.locked=f!==c;
     c=f;
    }
    shader.call(this,s,c);
  };
 });
 await page.goto(new URL('dev.html',import.meta.url).href);
 await page.waitForFunction(()=>window.fr);
 const [locked,jpg]=await page.evaluate(()=>{
  const sheet=document.createElement('canvas'),x=sheet.getContext('2d');
  sheet.width=1920;sheet.height=1080;
  [42.1,45,47.9,48.1,51,53.9,96.1,99,101.9].forEach((t,i)=>{
   fr(t);x.drawImage(cv,640*(i%3),360*Math.floor(i/3));
  });
  return [window.locked,sheet.toDataURL('image/jpeg',.94).split(',')[1]];
 });
 if(!locked)throw Error('Camera progress was not found');
 writeFileSync(process.argv[2]||new URL('media/wind.jpg',import.meta.url),Buffer.from(jpg,'base64'));
}finally{await browser.close()}
