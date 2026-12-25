// node perf.mjs [h=1440] [regex=>replacement] [shots]   median and worst frame time of every shot after warm-up (dev tool)
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
const h=+(process.argv[2]||1440),b=await puppeteer.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu'],protocolTimeout:100000})
try{const p=await b.newPage();const rep=(process.argv[3]||'').split('=>'),shots=(process.argv[4]||'0,1,2,3,4,5,6,7,8,9,10,11').split(',').map(Number)
await p.evaluateOnNewDocument((h,rep)=>{window.CAP=1;CAPW=h*16/9;CAPH=h;const o=WebGL2RenderingContext.prototype.shaderSource;if(rep[1])WebGL2RenderingContext.prototype.shaderSource=function(a,b){const c=b.replace(new RegExp(rep[0]),rep[1]);if(c!=b)window.hit=1;o.call(this,a,c)}},h,rep)
await p.goto(new URL('dev.html',import.meta.url).href);const t0=Date.now();await p.waitForFunction(()=>window.fr,{timeout:90000});console.log('init',Date.now()-t0,'ms')
if(rep[1])console.log(process.argv[3],await p.evaluate(()=>window.hit))
for(const j of shots)console.log('shot',j,await p.evaluate(j=>{const z=new Uint8Array(4),a=[];for(let i=0;i<34;i++){const s=performance.now();fr(j*10+(i<12?i*.02:i*.27));gl.readPixels(0,0,1,1,6408,5121,z);if(i>11)a.push(performance.now()-s)}a.sort((x,y)=>x-y);return 'median '+a[11].toFixed(1)+' max '+a[21].toFixed(1)},j))
}finally{await b.close()}
