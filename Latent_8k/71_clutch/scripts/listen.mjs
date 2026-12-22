// node 71_clutch/scripts/listen.mjs   checks the rendered soundtrack bar by bar: level into the limiter, loudness, and which notes really sound against the chord
import puppeteer from '../../tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js'
const browser=await puppeteer.launch({executablePath:process.env.BROWSER||'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--use-angle=d3d11','--enable-gpu']})
try{
 const page=await browser.newPage()
 page.on('pageerror',e=>console.log('pageerror',e.message))
 await page.evaluateOnNewDocument(()=>window.CAP=1)
 await page.goto(new URL('../dev.html',import.meta.url).href)
 await page.waitForFunction(()=>window.fr,{timeout:60000})
 console.log(await page.evaluate(()=>{
  const S=48000,L=audio.getChannelData(0),Rr=audio.getChannelData(1),bar=S*240/124,N='C C# D Eb E F F# G G# A Bb B'.split(' '),out=[]
  const sc=[[5,9,0,4],[7,11,2,5],[4,7,11,2],[9,0,4,7]]
  for(let b=0;b<66;b++){
   let e=0,ch=Array(12).fill(0),o=b*bar|0,n=bar|0
   for(let i=0;i<n;i++)e+=(L[o+i]**2+Rr[o+i]**2)/2
   // Goertzel on every semitone C3-B6, in 4 windows a bar
   for(let m=48;m<96;m++)for(let w=0;w<4;w++){
    const c=2*Math.cos(6.283185*440*2**((m-69)/12)/S),len=n>>2;let a=0,p=0,q
    for(let i=0;i<len;i++){q=(L[o+w*len+i]+Rr[o+w*len+i])*(.5-.5*Math.cos(6.283185*i/len))+c*a-p;p=a;a=q}
    ch[m%12]+=a*a+p*p-c*a*p}
   const T=ch.reduce((x,y)=>x+y),u=b>53&&b<63?2:0,key=[0,2,4,5,7,9,11].map(x=>(x+u)%12),c=sc[(b>43?b+2:b)%4].map(x=>(x+u)%12),f=l=>(100*l.reduce((s,k)=>s+ch[k],0)/T).toFixed(0).padStart(3)
   out.push(String(b).padStart(2)+' limiter in '+pre[b].toFixed(2)+'  rms '+Math.sqrt(e/n).toFixed(3)+'  in key '+f(key)+'%  chord '+f(c)+'%  '+ch.map((v,i)=>[v,N[i]]).sort((a,b)=>b[0]-a[0]).slice(0,5).map(([v,k])=>k+(100*v/T).toFixed(0)).join(' '))}
  return out.join('\n')}))
}finally{await browser.close()}
