// node nan.mjs w t0 t1 step : looks for numbers that are not numbers in the pictures between the passes
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
const [,,w,a,z,st]=process.argv,h=w*9/16
const b=await puppeteer.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'],protocolTimeout:300000})
try{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message))
await p.evaluateOnNewDocument((w,h)=>{window.CAP=1;CAPW=w;CAPH=h},+w,h)
await p.goto(new URL('dev.html',import.meta.url).href);await p.waitForFunction(()=>window.fr,{timeout:90000})
for(let t=+a;t<+z;t+=60*st){const r=await p.evaluate((t0,z,st)=>{const W=cv.width/1.5|0,H=cv.height/1.5|0,R=[];let n=0,nt=0
 const rd=(f,at,W,H)=>{gl.bindFramebuffer(36160,FB[f]);gl.readBuffer(36064+at);const A=new Float32Array(W*H*4);gl.readPixels(0,0,W,H,6408,5126,A);gl.readBuffer(36064);return A}
 for(let k=0;k<60&&t0+k*st<z;k++){fr(t0+k*st);nt++
  const A=rd(6,0,W,H),A2=rd(7,0,cv.width,cv.height);let c=0;for(let i=0;i<A2.length;i++)if(!isFinite(A2[i])){c++;if(R.length<4)R.push("history "+[(t0+k*st).toFixed(3),i/4%cv.width|0,i/4/cv.width|0])};for(let i=0;i<A.length;i++)if(A[i]!==A[i]||!isFinite(A[i])){c++;if(R.length<4&&i%4==0){const g=rd(3,0,W,H).slice(i,i+4),m=rd(3,1,W,H).slice(i,i+4);R.push([(t0+k*st).toFixed(2),i/4%W,i/4/W|0,'col',...g,'nd',...m].map(x=>x.toFixed?+x.toFixed(4):x).join(' '))}}
  if(c)n++}
 return [n,nt,R]},t,+z,+st);if(r[0]||process.env.V)console.log(t,'frames with holes',r[0],'of',r[1],r[2].join('\n   '))}
console.log('done',a,z)
}finally{await b.close()}
