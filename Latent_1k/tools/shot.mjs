// node tools/shot.mjs page.html out.jpg columns t1 t2 ... : pictures of the whole page at chosen seconds, fake clock (TMPDIR_SHOT: where single frames go)
import {createRequire} from 'module';import fs from 'fs';import path from 'path';import {execFileSync} from 'child_process';
const pp=createRequire(new URL('../../Latent_8k/tools/x.js',import.meta.url))('puppeteer-core');
const [,,f,out,cols,...ts]=process.argv,dir=(process.env.TMPDIR_SHOT||'.')+'/_'+path.basename(out,'.jpg');fs.mkdirSync(dir,{recursive:true});
const b=await pp.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:'new',protocolTimeout:25000,args:['--use-angle=d3d11','--enable-gpu']});
const kill=setTimeout(async()=>{console.log('TIMEOUT');await b.close();process.exit(1)},50000);
try{const [p]=await b.pages();await p.setViewport({width:1280,height:720});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('log',m.text()));
await p.evaluateOnNewDocument(()=>{window.RAF=requestAnimationFrame;window.requestAnimationFrame=window.setInterval=f=>window.RF=f;const G=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t){const g=G.call(this,t+'',{preserveDrawingBuffer:true});window.GL=g;const c=g.compileShader.bind(g);g.compileShader=s=>{c(s);if(!g.getShaderParameter(s,35713))console.log(g.getShaderInfoLog(s))};return g};
window.AudioContext=class{constructor(){this.sampleRate=44100;this.currentTime=0;this.destination={};window.AC=this}createScriptProcessor(){return window.SP={connect(){},disconnect(){}}}}});
await p.goto('file:///'+path.resolve(f).replace(/\\/g,'/'));await p.mouse.click(640,300);
let i=0;for(const t of ts){await p.evaluate(t=>{AC.currentTime=+t;RF(0);return new Promise(r=>RAF(()=>RAF(r)))},t);await p.screenshot({path:`${dir}/s${String(i++).padStart(2,'0')}.png`})}
const ms=await p.evaluate(()=>{const x=new Uint8Array(4),a=performance.now();for(let i=0;i<20;i++){AC.currentTime=i*4;RF(0);GL.readPixels(0,0,1,1,6408,5121,x)}return(performance.now()-a)/20});console.log('ms per frame',ms.toFixed(2));
execFileSync('ffmpeg',['-v','error','-y','-start_number','0','-i',dir+'/s%02d.png','-frames:v','1','-vf',`trim=end_frame=${ts.length},scale=${1920/cols|0}:-1,tile=${cols}x${Math.ceil(ts.length/cols)}`,'-q:v','3',out])}catch(e){console.log('FAIL',e.message)}
clearTimeout(kill);await b.close();
