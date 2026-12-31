// node snd.mjs page.html seconds : runs the page's audio callback in node, writes wav, level, cost
import fs from 'fs';const [,,f,sec='90']=process.argv;const js=fs.readFileSync(f,'latin1').match(/<script>([\s\S]*)<\/script>/)[1];
let SP;const any=()=>new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>0:any(),apply:()=>any()});
globalThis.AudioContext=class{constructor(){this.sampleRate=44100;this.currentTime=0;this.destination={}}createScriptProcessor(n){globalThis.BS=n;return SP={connect(){}}}};
globalThis.requestAnimationFrame=()=>{};
for(const k of 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_$')if(new RegExp('id='+(k=='$'?'\\$':k)+'\\b').test(fs.readFileSync(f,'latin1')))globalThis[k]={getContext:()=>new Proxy({},{get:()=>()=>({})}),innerHTML:'',style:{}};
(0,eval)(js);const h=globalThis.onclick;h({});const N=Math.ceil(sec*44100/BS),o=new Float32Array(N*BS);const t0=Date.now();
for(let i=0;i<N;i++){const a=o.subarray(i*BS,i*BS+BS);SP.onaudioprocess({outputBuffer:{getChannelData:()=>a}})}
console.log(f,'CPU per second of sound',((Date.now()-t0)/sec).toFixed(1),'ms');
for(let s=0;s<sec;s+=8){let p=0,r=0,n=0,b=0;for(let i=s*44100;i<Math.min(o.length,(s+8)*44100);i++){const v=o[i];if(!(v==v))b++;p=Math.max(p,Math.abs(v));r+=v*v;n++}console.log(String(s).padStart(3)+'s peak',p.toFixed(2),'rms dB',(10*Math.log10(r/n)).toFixed(1),b?'NaN '+b:'')}
const w=Buffer.alloc(44+o.length*2);w.write('RIFF',0);w.writeUInt32LE(36+o.length*2,4);w.write('WAVEfmt ',8);w.writeUInt32LE(16,16);w.writeUInt16LE(1,20);w.writeUInt16LE(1,22);w.writeUInt32LE(44100,24);w.writeUInt32LE(88200,28);w.writeUInt16LE(2,32);w.writeUInt16LE(16,34);w.write('data',36);w.writeUInt32LE(o.length*2,40);o.forEach((v,i)=>w.writeInt16LE(Math.max(-1,Math.min(1,v))*32767,44+i*2));fs.writeFileSync(f+'.wav',w);process.exit();
