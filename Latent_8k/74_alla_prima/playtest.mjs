// node playtest.mjs [file]  -> plays the release once in real time: errors, frame rate, end screen, replay
import path from 'node:path'
import {pathToFileURL,fileURLToPath} from 'node:url'
import puppeteer from '../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
const dir=path.dirname(fileURLToPath(import.meta.url))
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:'new',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--mute-audio','--window-size=1920,1080']})
const page=await browser.newPage(),bad=[]
page.on('console',m=>bad.push(m.text()));page.on('pageerror',e=>bad.push(e.message))
await page.evaluateOnNewDocument(()=>{window.draws=0;const f=WebGL2RenderingContext.prototype.drawArraysInstanced;WebGL2RenderingContext.prototype.drawArraysInstanced=function(...a){draws++;return f.apply(this,a)}})
const t0=Date.now()
await page.goto(pathToFileURL(path.join(dir,process.argv[2]||'intro.html')).href)
const ready=()=>page.waitForFunction(()=>/click to paint/.test(document.body?.innerText||''),{timeout:140000})
await ready();console.log('ready after',Date.now()-t0,'ms')
await page.mouse.click(400,300);const t1=Date.now(),d=await page.evaluate(()=>draws)
await new Promise(r=>setTimeout(r,1000));await ready()
const s=(Date.now()-t1)/1e3,n=await page.evaluate(()=>draws)-d
console.log('played',s.toFixed(1),'s,',(n/s).toFixed(1),'frames per second')
await page.mouse.click(400,300);await new Promise(r=>setTimeout(r,3000))
console.log('replay draws',await page.evaluate(()=>draws)-n-d,'messages',JSON.stringify(bad))
await browser.close()
