// Run the actual game logic with a fixed clock. Give the pilot only key inputs.
import fs from 'node:fs'
import vm from 'node:vm'
const src=fs.readFileSync(new URL('src/game.js',import.meta.url),'utf8')
export const tape=[]
vm.runInNewContext(src+`
function assert(ok){if(!ok)throw Error([stage,mode,x,y,air,found.length,t].join(' '))}
audio={resume(){}}
music=tone=()=>{}
press('Space')
press('KeyP');assert(mode=='pause')
press('Space')
while(mode=='play')update(1/60)
assert(mode=='lost')
press('Space')
for(let k=0;k<3;k++){
 assert(stage==k&&mode=='play')
 const route=[];tape.push([])
 for(let i=0;i<babies.length;i++){
 let b=babies[i],r=rocks[i]
 route.push([b.x,b.y,true])
 if(r)route.push([center(r.y)+(i%2?217:-217),r.y+48])
 }
 for(let r of rocks.slice().reverse())route.push([center(r.y)+223,r.y+80],[center(r.y)+214,r.y-113])
 route.push([640,118])
 for(let [u,v,ping] of route){
 for(let f=0;f<600&&mode=='play';f++){
 let dx=u-x-vx*.13,dy=v-y-vy*.13
 keys={KeyA:+(dx<-9),KeyD:+(dx>9),KeyW:+(dy<-9),KeyS:+(dy>9)}
 let fire=false
 if(ping&&hypot(x-u,y-v)<180&&!cool){press('Space');ping=false;fire=true}
 if(!fire&&!ping&&hypot(x-u,y-v)<54&&v!=118)break
 tape[k].push([keys.KeyA,keys.KeyD,keys.KeyW,keys.KeyS,fire]);update(1/120);if(mode=="play")update(1/120)
 }
 }
 console.log(k+1,mode,score,air,t,found.length)
 assert(mode==(k==2?'win':'clear'))
 ending=1;press('Space')
}
assert(stage==0&&score==0)
`,{tape,console,document:{querySelector(){return {getContext(){return {}}}}},requestAnimationFrame(){}})
