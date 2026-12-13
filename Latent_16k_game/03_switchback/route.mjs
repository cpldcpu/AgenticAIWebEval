import fs from 'node:fs'
import vm from 'node:vm'
export const runs = []
const js = fs.readFileSync(new URL('src/game.js', import.meta.url), 'utf8')
vm.runInNewContext(
  js +
    `
for(stage=0;stage<3;stage++){
 begin()
 let commands=[],hits=0,slides=0,push=0,off=0
 while(mode=='race'&&commands.length<2000){
 let curve=bend(at+8),target=0
 let gate=gates.find(a=>a.d>at&&a.d<at+72)
 if(gate)target=gate.x
 let car=vehicles.find(a=>a.d>at-6&&a.d<at+48)
 if(car&&abs(target-car.x)<.38)target=car.x==0?(side>0?.55:-.55):0
 let u=(target-side-steer*.085)*8+curve*min(1.05,speed/58)*.84
 let dir=abs(u)>.1?sign(u):0
 let slideKey=abs(curve)>.18&&charge<.98&&boost<.4
 keys={ArrowLeft:dir<0,ArrowRight:dir>0,Space:slideKey}
 commands.push([dir,slideKey])
 for(let i=0;i<6&&mode=='race';i++){
 let prev=hit
 update(1/120)
 if(hit>prev)hits++
 if(drift)slides++
 if(boost)push++
 if(abs(side)>.88)off++
 }
 }
 console.log(names[stage],mode,fmt(time),{passed,hits,slides,push,off})
 if(mode!='win')throw Error('Failed to finish')
 runs.push({commands,time})
}
`,
  {
    console,
    runs,
    document: {
      querySelector() {
        return {
          getContext() {
            return {}
          },
        }
      },
    },
    requestAnimationFrame() {},
  },
)
