// Play every room with an autopilot that only presses keys, inside the real game code.
// Each take is a list of commands. The resulting key tape is replayed in Edge by check.mjs.
//  {go:x}       walk to x and stop          {r:x} / {l:x}  run until past x
//  {j:d,h:n}    jump in direction d, hold jump n frames, keep steering until landed
//  {to:f}       idle until loop frame f      {cut:1}       press C
import fs from 'node:fs'
import vm from 'node:vm'
const src=fs.readFileSync(new URL('src/game.js',import.meta.url),'utf8')
export const routes=[
 // 1 COUNT IN
 [[{r:276},{j:1,h:14},{r:424},{j:1,h:14},{go:528},{j:1,h:14},{go:740},{j:1,h:14},{r:1040}]],
 // 2 FIRST TAKE
 [[{go:124},{cut:1}],[{r:440},{j:1,h:14},{r:1090}]],
 // 3 HARMONY
 [[{go:732},{cut:1}],[{go:640},{j:1,h:14},{j:1,h:14},{r:1060}]],
 // 4 WRONG NOTE
 [[{r:410},{j:1,h:14}],[{go:250},{to:110},{r:410},{j:1,h:14},{r:570},{j:1,h:14},{r:1050}]],
 // 5 BACKING VOCALS
 [[{go:284},{cut:1}],[{go:330},{j:-1,h:14},{j:-1,h:14},{go:124},{cut:1}],[{go:500},{to:200},{r:1080}]],
 // 6 ELEVATOR MUSIC
 [[{go:200},{to:150},{go:248},{cut:1}],[{r:470},{j:1,h:10},{to:245},{r:1050}]],
 // 7 CHORD
 [[{go:736},{cut:1}],[{go:640},{j:1,h:14},{cut:1}],[{go:680},{to:160},{j:1,h:14},{j:1,h:14},{r:1050}]],
 // 8 STAGE DIVE, par 1: stand on echo 1's head, ride its jump, jump again at the top
 [[{go:736},{to:200},{j:0,h:14}],[{go:640},{j:1,h:14},{to:217},{j:1,h:14},{r:1050}]],
 // 9 DEAD AIR
 [[{r:490},{j:1,h:14}],[{go:300},{to:110},{r:490},{j:1,h:14},{r:650},{j:1,h:14},{go:1044},{cut:1}],[{go:300},{to:260},{l:130}]],
 // 10 RELAY, par 1: the same echo holds A for us, then climbs to hold B
 [[{l:262},{j:-1,h:14},{go:84},{to:110},{go:150},{j:1,h:14},{j:1,h:14},{go:724},{cut:1}],[{go:440},{to:80},{go:700},{to:300},{r:1084}]],
 // 11 MASTER TAKE, par 2: echo 1 is a step, then a bridge; echo 2 drives the lift
 [[{go:244},{to:80},{r:450},{j:1,h:14}],[{go:300},{j:-1,h:14},{j:-1,h:14},{go:170},{to:310},{go:124},{cut:1}],
  [{go:400},{to:170},{r:450},{j:1,h:14},{r:596},{j:1,h:14},{r:900},{j:1,h:10},{to:470},{r:1080}]],
 // 12 FULL MIX, par 3: step-then-bridge, door holder, lift driver who waits for us
 [[{go:244},{to:80},{r:410},{j:1,h:14}],[{go:300},{j:-1,h:14},{j:-1,h:14},{go:124},{cut:1}],
  [{go:400},{to:170},{r:410},{j:1,h:14},{r:560},{j:1,h:14},{go:850},{to:300},{go:808},{cut:1}],
  [{go:400},{to:175},{r:410},{j:1,h:14},{r:560},{j:1,h:14},{r:870},{j:1,h:10},{to:455},{r:1080}]],
]
export const tapes=[]
const stub=new Proxy(function(){},{get:(t,k)=>k==Symbol.toPrimitive?()=>0:stub,apply:()=>stub,construct:()=>stub,set:()=>true})
const only=process.argv[2]?+process.argv[2]-1:-1
const ctx={routes,tapes,console,only,document:{querySelector:()=>({getContext:()=>stub}),createElement:()=>({getContext:()=>stub})},
 localStorage:{},requestAnimationFrame(){},AudioContext:stub}
vm.runInNewContext(src+`
;(()=>{
const DIR={'-1':'ArrowLeft',1:'ArrowRight'}
let tape
function frameKeys(o){keys={ArrowLeft:o.l?1:0,ArrowRight:o.r?1:0,Space:o.j?1:0};tick();tape.push((o.l?1:0)|(o.r?2:0)|(o.j?4:0))}
function cmd(c){
 let n=0
 const guard=()=>{if(++n>1200)throw Error('stuck '+JSON.stringify(c)+' '+[room,phase,f,p.x|0,p.y|0])}
 if(c.cut){press1('KeyC');tape.push('C');return}
 if(c.go!=null)for(;;){const d=c.go-p.x;if(process.env.DEBUG>1&&n%20==0)console.log("      go",f,phase,p.x.toFixed(2),p.vx.toFixed(3));if(abs(d)<3&&abs(p.vx)<1.1)return;const brake=abs(p.vx)*1.4;frameKeys(abs(d)>brake?d>0?{r:1}:{l:1}:{});guard();if(phase!='roll'&&phase!='ready')return}
 if(c.r!=null)while(p.x<c.r&&phase!='clear'){frameKeys({r:1});guard();if(phase=='die'||phase=='rew')return}
 if(c.l!=null)while(p.x>c.l&&phase!='clear'){frameKeys({l:1});guard();if(phase=='die'||phase=='rew')return}
 if(c.to!=null)while(f<c.to&&phase=='roll'){frameKeys({});guard()}
 if(c.w!=null)for(let i=0;i<c.w;i++)frameKeys({})
 if(c.j!=null){
  const k=c.j>0?'r':c.j<0?'l':'x'
  for(let i=0;i<c.h;i++){frameKeys({[k]:1,j:1});guard()}
  while(!p.on&&phase=='roll'){frameKeys({[k]:1});guard()}
 }
}
routes.forEach((takesList,i)=>{
 if(only>=0&&only!=i)return
 tape=[];load(i)
 takesList.forEach((list,k)=>{
  for(const c of list){cmd(c);if(process.env.DEBUG)console.log("   ",JSON.stringify(c),phase,f,p.x.toFixed(1),p.y.toFixed(1),p.on);if(phase=="clear")break}
  if(phase=='clear')return
  // let the loop run out, die or rewind, then wait for the next take
  let n=0;while(phase!='ready'){frameKeys({});if(++n>2000)throw Error('no rewind')}
  console.log('  take',k+1,'->',takes.length,'echoes',takes.map(e=>[e.x[len-1]|0,e.y[len-1]|0,e.s[len-1]&7].join(',')).join(' | '))
 })
 const ok=phase=='clear'
 console.log((ok?'PASS ':'FAIL ')+(i+1)+' '+ROOMS[i][0]+'  echoes '+takes.length+' par '+par+'  frame '+f+'/'+len+'  at '+[p.x|0,p.y|0])
 if(!ok)process.exitCode=1
 tapes[i]=tape
})
})()`,{...ctx,process})
