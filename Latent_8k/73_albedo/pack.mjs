// Release packer: searches shader identifier names against the size after Roadroller, then writes the html files.
//   node pack.mjs search <seed> <seconds> <candidate.json>     run several seeds at once
//   node pack.mjs write <candidate.json> [...]                 packs the smallest candidate with Roadroller level 2
// Renaming cannot change what a shader computes. tools/build.mjs still makes dev.html.
import {readFileSync,writeFileSync} from 'node:fs'
import zlib from 'node:zlib'
import {minify as terser} from '../tools/node_modules/terser/main.js'
import zopfli from '../tools/node_modules/@gfx/zopfli/dist/index.js'
import {Packer} from '../tools/node_modules/roadroller/index.mjs'
import {scoped} from '../tools/glslmin.mjs'
import {preparePlayback} from '../tools/pacing.mjs'
const [,,mode,...arg]=process.argv
const pack=(code,options)=>new Packer([{data:code,type:'js',action:'eval'}],options)
if(mode=='search'){
 const [seed0,seconds,file]=arg,read=f=>readFileSync(new URL('src/'+f,import.meta.url),'utf8')
 const s=scoped(read('scene.frag'),['R','A','B','O']),nm=s.init()
 const main=preparePlayback(read('main.js')).split('\n').filter(l=>!/\/\/DEV\s*$/.test(l)).join('\n')
 const first=JSON.stringify(s.render(nm)),t=(await terser(main.replace('SCENE_SRC',()=>first),{ecma:2020,toplevel:true,
  compress:{passes:4,unsafe:true,unsafe_arrows:true,unsafe_math:true,booleans_as_integers:true,hoist_vars:false},mangle:{toplevel:true},format:{comments:false}})).code.replace(/;$/,'')
 const str=first.slice(1,-1);if(!t.includes(str))throw Error('shader string not found')
 const [a,b]=t.split(str),fill=()=>a+JSON.stringify(s.render(nm)).slice(1,-1)+b
 const p=pack(fill(),{});await p.optimize(1)
 const o=p.options,cost=()=>pack(fill(),o).makeDecoder().estimateLength()
 let seed=+seed0,best=cost(),start=best,n=0,end=Date.now()+seconds*1e3
 const rnd=n=>{seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)%n}
 while(Date.now()<end){
  const i=rnd(s.n),name=s.pool[rnd(s.pool.length)],old=nm[i],moved=[]
  if(name===old)continue
  nm[i]=name
  for(let j=0;j<s.n;j++)if(j!==i&&nm[j]===name&&!s.ok(nm,j)){nm[j]=old;moved.push(j)}
  const c=s.ok(nm,i)&&moved.every(j=>s.ok(nm,j))?cost():1e9;n++
  if(c<=best)best=c;else{nm[i]=old;for(const j of moved)nm[j]=name}
 }
 writeFileSync(file,JSON.stringify({best,code:fill()}))
 console.log('seed',seed0,start,'->',best,'after',n,'tries')
}else{
 const {best,code}=arg.map(f=>JSON.parse(readFileSync(f,'utf8'))).sort((a,b)=>a.best-b.best)[0]
 const p=pack(code,{});await p.optimize(2)
 const d=p.makeDecoder(),js=d.firstLine+d.secondLine;let got
 new Function('eval',js)(s=>{got=s})
 const plain=s=>s.replace(/\\u([0-9a-f]{4})/g,(_,h)=>String.fromCharCode(parseInt(h,16)))
 if(plain(String(got))!==plain(code))throw Error('does not unpack to the input')
 let html
 for(const numiterations of [50,300,1000]){
  const z=Buffer.from(await zopfli.deflateAsync(Buffer.from(js),{numiterations})),e=[]
  for(const b of z){const p=e.at(-1);if(b==0||b==13||b==1||b==62&&(e.length<2||p==45||p==33))e.push(1,b^64);else e.push(b)}
  if(e.at(-1)==45)continue
  const h=Buffer.concat([Buffer.from('<meta charset=l9><!--'),Buffer.from(e),Buffer.from(`--><script>t=new TextDecoder('l9').decode(new Uint8Array(256).map((_,i)=>i));s=document.currentScript.previousSibling.data;for(b=[],i=0;c=s[i++];)b.push((c=t.indexOf(c))-1?c:t.indexOf(s[i++])^64);new Response(new Blob([new Uint8Array(b)]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text().then(eval)</script>`)])
  if(!html||h.length<html.length){
   html=h
   const head=n=>`<svg onload="fetch\`#\`.then(t=>t.blob()).then(t=>new Response(t.slice(${n}).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text()).then(eval)">`
   writeFileSync(new URL('intro_fetch.html',import.meta.url),Buffer.concat([Buffer.from(head(head(999).length)),z]))
  }
 }
 writeFileSync(new URL('intro.html',import.meta.url),html)
 writeFileSync(new URL('intro.html.br',import.meta.url),zlib.brotliCompressSync(Buffer.from('<body><script>'+code+'</script>'),{params:{[zlib.constants.BROTLI_PARAM_QUALITY]:11}}))
 console.log('intro.html',html.length,'bytes,',8192-html.length,'free')
}
