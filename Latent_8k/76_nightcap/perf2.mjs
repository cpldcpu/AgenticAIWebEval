// node perf2.mjs h shots "from=>to" ... : frame time of shader variants, one after the other. Text is replaced in src/scene.frag's build
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
const [,,h,shots,...vs]=process.argv,b=await puppeteer.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu'],protocolTimeout:100000})
try{for(const v of ['',...vs]){const p=await b.newPage()
await p.evaluateOnNewDocument((h,v)=>{window.CAP=1;window.miss=[];CAPW=h*16/9;CAPH=h;const o=WebGL2RenderingContext.prototype.shaderSource;window.hit=0;WebGL2RenderingContext.prototype.shaderSource=function(a,c){for(const r of v.split(';;')){const [x,y]=r.split('=>');if(x&&c.includes(x)){c=c.replaceAll(x,y);hit++}}o.call(this,a,c)}},+h,v)
await p.goto(new URL('dev.html',import.meta.url).href);await p.waitForFunction(()=>window.fr,{timeout:90000})
let s=(v||'as it is')+' hits '+await p.evaluate(()=>hit)+':'
for(const j of shots.split(','))s+=' '+j+'s '+await p.evaluate(j=>{const z=new Uint8Array(4),a=[];for(let i=0;i<50;i++){const s=performance.now();fr(j+i/60);gl.readPixels(0,0,1,1,6408,5121,z);if(i>15)a.push(performance.now()-s)}a.sort((x,y)=>x-y);return a[17].toFixed(1)},+j)
console.log(s);await p.close()}
}finally{await b.close()}
