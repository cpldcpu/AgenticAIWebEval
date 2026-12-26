// node video.mjs height firstShot lastShot out.mkv : renders whole shots of dev.html frame by frame, nearly lossless.
// A shot starts without memory of the one before, so that parts made side by side join exactly
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
const [,,h,a,z,out]=process.argv
const b=await puppeteer.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'],protocolTimeout:600000})
try{
 const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message))
 await p.evaluateOnNewDocument(h=>{window.CAP=1;window.CAPH=h},+h)
 await p.goto(new URL('dev.html',import.meta.url).href);await p.waitForFunction(()=>window.fr,{timeout:90000})
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','60','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','10','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']})
 let t0=Date.now()
 for(let i=a*720;i<(+z+1)*720;i+=10){
  const l=await p.evaluate(async i=>{
   const r=[]
   for(let k=0;k<10;k++){
    fr((i+k)/60+1e-5)
    const blob=await new Promise(f=>cv.toBlob(f,'image/jpeg',.97)),u=new Uint8Array(await blob.arrayBuffer())
    let s='';for(let j=0;j<u.length;j+=32768)s+=String.fromCharCode(...u.subarray(j,j+32768))
    r.push(btoa(s))
   }
   return r
  },i)
  for(const s of l)if(!ff.stdin.write(Buffer.from(s,'base64')))await once(ff.stdin,'drain')
  if(i%720==0)console.log('shot',i/720,((Date.now()-t0)/1e3).toFixed(0)+' s')
 }
 ff.stdin.end();await once(ff,'close');console.log(out,'done',((Date.now()-t0)/1e3).toFixed(0)+' s')
}finally{await b.close()}
