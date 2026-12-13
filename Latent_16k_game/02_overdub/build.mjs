import {fileURLToPath} from 'node:url'
import fs from 'node:fs'
import {deflateRawSync} from 'node:zlib'
import {createRequire} from 'node:module'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const {minify}=createRequire(new URL('../../Latent_8k/tools/package.json',import.meta.url))('terser')
const source=fs.readFileSync('src/game.js','utf8')
const js=(await minify(source,{toplevel:true,compress:{passes:3},mangle:{toplevel:true}})).code
const header='< !doctype html><meta charset=utf-8><title>Overdub | Latent</title><style>*{margin:0;background:#0c0712}canvas{position:absolute;inset:0;margin:auto;width:min(100vw,177.777vh);height:min(56.25vw,100vh)}</style><canvas width=1280 height=720></canvas><script>'.replace('< !','<!')
const packed=deflateRawSync(js,{level:9}).toString('base64')
const file=header+"new Response(new Blob([Uint8Array.from(atob('"+packed+"'),c=>c.charCodeAt())]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text().then(eval)</script>"
console.log(source.length,'source',js.length,'minified',Buffer.byteLength(file),'release')
if(Buffer.byteLength(file)>16384)throw Error('Over budget')
fs.writeFileSync('game.html',file)
