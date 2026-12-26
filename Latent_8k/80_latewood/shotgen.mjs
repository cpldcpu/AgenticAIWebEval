// node shotgen.mjs : packs the shot table (the //S lines of src/main.js) into the string S
import {readFileSync,writeFileSync} from 'node:fs'
let f=new URL('src/main.js',import.meta.url),s=readFileSync(f,'utf8'),k=[.5,.12,1.1,.01,.01,.01,.5,.2,1,.05,.08,.0025,.12,.02,.05,.0005,.002,.1]
const t=[...s.matchAll(/^\/\/S (.*)$/gm)].map(m=>m[1].split(',').map((v,i)=>{let c=80+Math.round(v/k[i]);if(c<33||c>126)throw Error(m[1]+' col '+i);if([39,92,96,34].includes(c))c++;return String.fromCharCode(c)}).join('')).join('')
s=s.replace(/^S='.*',$/m,()=>`S='${t}',`);writeFileSync(f,s);console.log(t.length,t)
