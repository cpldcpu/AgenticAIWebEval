// node tools/check.mjs page.html file.br : the Brotli file must unpack to the page. In a release, intro.html may add the "click to start" line after it.
import z from 'zlib';import fs from 'fs';const [,,a,b]=process.argv;
try{const d=z.brotliDecompressSync(fs.readFileSync(b)),p=fs.readFileSync(a),rest=p.subarray(d.length).toString();
const ok=p.subarray(0,d.length).equals(d)&&(rest==''||rest.startsWith('\n<!-- Not part of the 1k'));
console.log(b,fs.statSync(b).size,'bytes, unpacks to the same page:',ok,rest?'(plus the start line)':'');process.exitCode=ok?0:1}catch(e){console.log('BAD',e.message);process.exitCode=1}
