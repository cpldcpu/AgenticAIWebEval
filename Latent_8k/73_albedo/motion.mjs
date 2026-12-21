// node motion.mjs out.jpg t [n=6] [stepFrames=1] [w=1280] : consecutive 60 fps frames; prints change per pixel, also with the camera held still (HOLD=1)
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
import {writeFileSync,mkdtempSync,rmSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {tmpdir} from 'node:os'
const [,,out,t,n=6,step=1,w=1280]=process.argv,h=w*9/16
const b=await puppeteer.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'],protocolTimeout:180000})
try{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message))
await p.evaluateOnNewDocument((w,h)=>{window.CAP=1;CAPW=w;CAPH=h},+w,h)
await p.goto(new URL('dev.html',import.meta.url).href);await p.waitForFunction(()=>window.fr,{timeout:90000})
if(process.env.HOLD)await p.evaluate(j=>{for(let i=5;i<10;i++)SS[j][i]=0},+t/12|0)
await p.evaluate((t)=>{const z=new Uint8Array(4);for(let i=50;i>0;i--){fr(t-i/60);gl.readPixels(0,0,1,1,6408,5121,z)}},+t)
const dir=mkdtempSync(tmpdir()+'/mot')
for(let i=0;i<n;i++){
 const r=await p.evaluate((t,st)=>{const W=cv.width,H=cv.height,a=new Uint8Array(W*H*4);for(let k=0;k<st;k++)fr(t+k/60);gl.readPixels(0,0,W,H,6408,5121,a);const s=cv.toDataURL('image/png').split(',')[1];let d=0,big=0;if(window.PV)for(let i=0;i<a.length;i+=4){const e=Math.abs(a[i+1]-PV[i+1]);d+=e;if(e>24)big++}window.PV=a;return [s,(d/W/H).toFixed(2),(big/W/H*1e4).toFixed(1)]},+t+i*step/60,+step)
 writeFileSync(`${dir}/${i}.png`,Buffer.from(r[0],'base64'));if(i)console.log('t',t,'frame',i,'mean diff',r[1],'px>24 per 10k',r[2])}
execFileSync('ffmpeg',['-y','-loglevel','error','-i',dir+'/%d.png','-vf',`tile=2x${Math.ceil(n/2)}`,'-frames:v','1','-q:v','2',out]);rmSync(dir,{recursive:true})
}finally{await b.close()}
