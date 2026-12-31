// real playback, real clock: node play.mjs file seconds jump  (jump: start the show at that second)
import {createRequire} from 'module';import fs from 'fs';import path from 'path';
const pp=createRequire(new URL('../../Latent_8k/tools/x.js',import.meta.url))('puppeteer-core');const [,,f,sec='10',wrap='']=process.argv;
const b=await pp.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:'new',protocolTimeout:25000,args:['--use-angle=d3d11','--enable-gpu']});
const kill=setTimeout(async()=>{console.log('TIMEOUT');await b.close();process.exit(1)},(+sec+45)*1000);
try{const [p]=await b.pages();await p.setViewport({width:1920,height:1080});p.on('pageerror',e=>console.log(f,'ERR',e.message));p.on('console',m=>console.log(f,'log',m.text()));
await p.evaluateOnNewDocument(()=>{window.ST={cb:0,ms:0,max:0,peak:0,fr:0};const C=AudioContext.prototype,o=C.createScriptProcessor;C.createScriptProcessor=function(...a){const n=o.apply(this,a);const d=Object.getOwnPropertyDescriptor(ScriptProcessorNode.prototype,'onaudioprocess');Object.defineProperty(n,'onaudioprocess',{set(h){d.set.call(n,e=>{const t=performance.now();h(e);const m=performance.now()-t;ST.cb++;ST.ms+=m;ST.max=Math.max(ST.max,m);for(const v of e.outputBuffer.getChannelData(0))ST.peak=Math.max(ST.peak,Math.abs(v))})}});ST.rate=this.sampleRate;return n};
const r=requestAnimationFrame;window.requestAnimationFrame=g=>r(t=>{ST.fr++;g(t)})});
await p.goto(f.startsWith('http')?f:'file:///'+path.resolve(f).replace(/\\/g,'/'));await p.screenshot({path:f.replace(/\W/g,'_')+'.start.png'});await p.mouse.click(960,500);
if(wrap)await p.evaluate(w=>{const m=window[w.split('=')[0]];window[w.split('=')[0]]=+w.split('=')[1]},wrap);
await new Promise(r=>setTimeout(r,sec*1000));const s=await p.evaluate(()=>ST);await p.screenshot({path:f.replace(/\W/g,'_')+'.play.png'});
console.log(f,wrap,'callbacks/s',(s.cb/sec).toFixed(1),'of',(s.rate/2048).toFixed(1),'| callback ms avg',(s.ms/s.cb).toFixed(1),'max',s.max.toFixed(1),'budget',(2048e3/s.rate).toFixed(1),'| frames/s',(s.fr/sec).toFixed(0),'| peak',s.peak.toFixed(2))}catch(e){console.log(f,'FAIL',e.message)}clearTimeout(kill);await b.close();
