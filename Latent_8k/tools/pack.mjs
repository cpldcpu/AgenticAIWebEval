// Release packer for intros with all their passes in one shader, src/scene.frag. Searches identifier names against the size
// after Roadroller, which build.mjs with RENAME_OPT does not do.
//   node tools/pack.mjs <introDir> dev                                       writes dev.html (RAW=1: shader not minified)
//   node tools/pack.mjs <introDir> search <seed> <seconds> <candidate.json>  run several seeds at once
//   node tools/pack.mjs <introDir> write <candidate.json> [...]              packs the smallest candidate, writes the html files
// OUT=<dir> writes the html files somewhere else, for tests. Candidate files are relative to the current folder.
// Lines of main.js ending in //DEV are only in dev.html, lines ending in //REL only in the release.
// Renaming cannot change what a shader computes.
import {readFileSync,writeFileSync} from 'node:fs'
import path from 'node:path'
import zlib from 'node:zlib'
import {minify as terser} from 'terser'
import zopfli from '@gfx/zopfli'
import {Packer} from 'roadroller'
import {minify,scoped} from './glslmin.mjs'
import {preparePlayback} from './pacing.mjs'
const [,,dir='',mode,...arg]=process.argv,src=f=>readFileSync(path.join(dir,'src',f),'utf8').replace(/\r/g,''),out=f=>path.join(process.env.OUT||dir,f)
const pack=(code,options)=>new Packer([{data:code,type:'js',action:'eval'}],options)
if(mode=='dev'){
 const main=preparePlayback(src('main.js')).split('\n').filter(l=>!/\/\/REL\s*$/.test(l)).join('\n'),scene=src('scene.frag')
 writeFileSync(out('dev.html'),'<meta charset=utf-8><body><script>\n'+main.replace('SCENE_SRC',()=>JSON.stringify(process.env.RAW?scene:minify(scene,['R','A','B','O'])))+'\n</script>')
}else if(mode=='search'){
 const [seed0,seconds,file]=arg
 const s=scoped(src('scene.frag'),['R','A','B','O']),nm=s.init()
 const main=preparePlayback(src('main.js')).split('\n').filter(l=>!/\/\/DEV\s*$/.test(l)).map(l=>l.replace(/ \/\/REL$/,'')).join('\n')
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
}else if(mode=='write'){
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
  const h=Buffer.concat([Buffer.from('<meta charset=l9><!--'),Buffer.from(e),Buffer.from(`--><script id=x>t=new TextDecoder('l9').decode(new Uint8Array(256).map((_,i)=>i));b=[];i=0;for(c of x.previousSibling.data)(c=t.indexOf(c))-1?(b.push(c^i),i=0):i=64;new Response(new Response(new Uint8Array(b)).body.pipeThrough(new DecompressionStream('deflate-raw'))).text().then(eval)</script>`)])
  if(!html||h.length<html.length){
   html=h
   const head=n=>`<svg onload="fetch\`#\`.then(t=>t.blob()).then(t=>new Response(t.slice(${n}).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text()).then(eval)">`
   writeFileSync(out('intro_fetch.html'),Buffer.concat([Buffer.from(head(head(999).length)),z]))
  }
 }
 writeFileSync(out('intro.html'),html)
 writeFileSync(out('intro.html.br'),zlib.brotliCompressSync(Buffer.from('<body><script>'+code+'</script>'),{params:{[zlib.constants.BROTLI_PARAM_QUALITY]:11}}))
 console.log('intro.html',html.length,'bytes,',8192-html.length,'free')
}else console.log('usage: see the first lines of this tool')
