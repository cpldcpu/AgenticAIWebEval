// Overdub / Latent 16K browser game 02 / readable source
// A four-track puzzle platformer: every take loops back as an echo you can use.
const C=document.querySelector('canvas'),main=C.getContext('2d'),
 {min,max,abs,floor,round,sin,cos,PI,random}=Math,TAU=2*PI,
 T=40,W=24,H=34,G=.7,JV=12.4,RUN=4.2,
 cream='#fff1d6',dim='#8e7ba6',ink='#140c1c',
 TR=['#ff5d73','#ffb13b','#38e0c0','#a08cff'],
 PC={a:'#ff8a5c',b:'#4cc8ff',c:'#c6f250'}
let g=main

// Rooms: name, loop seconds, par echoes, hint, 32x16 map.
// # wall  S start  E exit  ^ spikes  a b pads for doors A B  c pad for lifts  L lift  l lift top
const F='################################',O='##............................##'
const ROOMS=[
['COUNT IN',8,0,'ARROWS MOVE · SPACE JUMPS|REACH THE GLOWING DOOR',[F,F,O,O,O,O,O,O,O,O,O,
'##........................E...##',
'##...................###########',
'##..........##.......###########',
'##.S....##..##^^^##..###########',F]],
['FIRST TAKE',6,1,'A DOOR STAYS OPEN WHILE SOMEONE STANDS ON ITS PAD|STAND ON THE PAD AND PRESS C TO CUT · THE TAKE LOOPS AS AN ECHO',[F,F,
'##.....................#......##','##.....................#......##','##.....................#......##','##.....................#......##','##.....................#......##',
'##.....................#......##','##.....................#......##','##.....................#......##','##.....................#......##','##.....................#......##',
'##.....................A......##',
'##..........##.........A......##',
'##.a...S....##.........A...E..##',F]],
['HARMONY',6,1,'ECHOES ARE SOLID ON TOP|CUT A TAKE BY THE WALL · THEN CLIMB ON YOURSELF',[F,F,O,O,O,O,O,O,O,O,O,
'##........................E...##',
'##.................#############',
'##.................#############',
'##..S..............#############',F]],
['WRONG NOTE',6,1,'FAILED TAKES ARE KEPT TOO|THEIR BODIES STAY WHERE THEY FELL',[F,F,O,O,O,O,O,O,O,O,O,O,O,O,
'##..S......^^^^^^.........E...##',F]],
['BACKING VOCALS',8,2,'THE PAD IS UP ON THE LEDGE|ECHOES CAN STAND ON ECHOES',[F,F,
'##....................#.......##','##....................#.......##','##....................#.......##','##....................#.......##','##....................#.......##',
'##....................#.......##','##....................#.......##','##....................#.......##','##....................#.......##',
'##.a..................#.......##',
'#######...............A.......##',
'#######...............A.......##',
'#######...S...........A....E..##',F]],
['ELEVATOR MUSIC',8,1,'THE GREEN PAD DRIVES THE LIFT|TIMING IS PART OF THE TAKE',[F,F,O,O,O,O,O,
'##........................E...##',
'##..........l.##################',
'##............##################',
'##............##################',
'##............##################',
'##............##################',
'##............##################',
'##.S..c.....LL##################',F]],
['CHORD',8,2,'TWO TAKES MAKE A CHORD',[F,F,O,O,O,O,O,O,O,O,
'##........................E...##',
'##.................#############',
'##.................#############',
'##.................#############',
'##..S..............#############',F]],
['STAGE DIVE',8,1,'NO STACK OF TWO REACHES THAT LEDGE|RIDE A TAKE AS IT JUMPS',[F,F,O,O,O,O,O,O,O,
'##........................E...##',
'##.................#############',
'##.................#############',
'##.................#############',
'##.................#############',
'##..S..............#############',F]],
['DEAD AIR',8,2,'THE DOOR IS RIGHT HERE|THE PAD IS ACROSS THE SPIKES',[F,F,
'##....#.......................##','##....#.......................##','##....#.......................##','##....#.......................##','##....#.......................##',
'##....#.......................##','##....#.......................##','##....#.......................##','##....#.......................##','##....#.......................##',
'##....A.......................##',
'##....A.......................##',
'##.E..A...S..^^^^^^.......a...##',F]],
['RELAY',8,1,'ONE TAKE CAN PLAY TWO PARTS',[F,F,
'##.....................#########','##.....................#########','##.....................#########','##.....................#########',
'##.....................#########','##.....................#########','##.....................#########','##.....................#########',
'##................b....#########',
'##.....#########################',
'##..........A......B..........##',
'##...#......A......B..........##',
'##a..#...S..A......B.......E..##',F]],
['MASTER TAKE',10,2,'EVERYTHING YOU HAVE LEARNED|PAR NEEDS A RELAY',[F,F,
'##.........................E..##',
'##......................l.######',
'##........................######','##........................######','##........................######','##........................######',
'##........................######','##........................######','##........................######',
'##.c......................######',
'######....................######',
'######....................######',
'######..S...^^^^^^......LL######',F]],
['FULL MIX',12,3,'ALL FOUR TRACKS|OR THREE IF YOU PLAN THE PARTS',[F,F,
'##.................#.......E..##',
'##.................#..l.########',
'##.................#....########','##.................#....########','##.................#....########','##.................#....########',
'##.................#....########','##.................#....########','##.................#....########',
'##.a...............#....########',
'######.............A....########',
'######.............A....########',
'######..S..^^^^^^..Ac.LL########',F]]]

// ---------------------------------------------------------------- state
let mode='title',sel=0,clock=0,muted=0,keys={},held={},
 room,len,par,grid,pads,doors,lifts,ex,st,takes,rec,f,phase,timer,p,press={},openV={},
 msg='',msgT=0,loadT=0,parts=[],shake=0,rewF=0,kept,result,bgc,stamp=0
let best=[]
try{best=JSON.parse(localStorage.overdub||'[]')}catch(e){}

function load(i){
 room=sel=i;const r=ROOMS[i];len=r[1]*60;par=r[2];grid=r[4]
 pads=[];doors=[];lifts=[];openV={}
 grid.forEach((row,y)=>[...row].forEach((ch,x)=>{
  if(ch=='S')st={x:x*T+8,y:y*T+T-H}
  if(ch=='E')ex={x:x*T,y:y*T}
  if('abc'.includes(ch))pads.push({x:x*T,y:y*T,k:ch})
  if(ch=='A'||ch=='B')doors.push({x:x*T,y:y*T,k:ch.toLowerCase()})
  if(ch=='L'&&row[x-1]!='L'){
   let w=0,d=y;while(row[x+w]=='L')w++
   while(grid[d][x]!='l')d--
   lifts.push({x:x*T,w:w*T,y0:y*T,y1:d*T,y:y*T,py:y*T})
  }
 }))
 takes=[];mode='play';loadT=clock;prerender();newTake()
}

function newTake(){
 p={x:st.x,y:st.y,vx:0,vy:0,on:1,ride:0,coy:0,buf:0,face:1,sq:1}
 rec={x:[p.x],y:[p.y],s:[8]}
 f=0;phase='ready';timer=0;kept=0
 lifts.forEach(l=>l.y=l.py=l.y0)
 press={};pressCalc(1)
}

// ---------------------------------------------------------------- world queries
const over=(a,b)=>a.x<b.x+b.w&&a.x+a.w>b.x&&a.y<b.y+b.h&&a.y+a.h>b.y
const tile=(c,r)=>r<0||r>15||c<0||c>31?'#':grid[r][c]
function solid(c,r,b0,stat){
 const ch=tile(c,r)
 if(ch=='#')return 1
 if(stat||ch<'A'||ch>'B')return 0
 return !press[ch.toLowerCase()]&&!(b0&&over(b0,{x:c*T,y:r*T,w:T,h:T}))
}
function hits(x,y,w,h,b0,stat){
 for(let r=floor(y/T);r<=floor((y+h-.01)/T);r++)
  for(let c=floor(x/T);c<=floor((x+w-.01)/T);c++)if(solid(c,r,b0,stat))return 1
}
// An echo's body at loop frame t. Failed takes lie flat and low.
function body(k,t){
 const e=takes[k];t=min(t,len-1)
 const x=e.x[t],y=e.y[t],s=e.s[t]
 return (s&7)==4?{x:x-3,y:y+H-14,w:30,h:14,s,k,px:x,py:y}:{x,y,w:W,h:H,s,k,px:x,py:y}
}
const bodies=t=>takes.map((e,k)=>body(k,t))
function pressCalc(quiet){
 const bs=bodies(f),was=press
 if(phase!='die')bs.push({x:p.x,y:p.y,w:W,h:H})
 press={}
 for(const d of pads)if(bs.some(b=>over(b,{x:d.x+4,y:d.y+T-8,w:T-8,h:8})))press[d.k]=1
 if(!quiet){
  for(const k of 'abc')if(!press[k]!=!was[k])sfx(press[k]?'on':'off')
  for(const d of pads)if(press[d.k]&&!was[d.k])for(let i=0;i<12;i++)parts.push({x:d.x+20+(random()-.5)*30,y:d.y+T-10,vx:(random()-.5),vy:-random()*3-1,g:0,t:30,c:PC[d.k],s:3})
 }
}

// ---------------------------------------------------------------- simulation, 60 steps a second
function tick(){
 clock+=1/60
 if(msgT)msgT--
 shake*=.85
 for(const q of parts){q.x+=q.vx;q.y+=q.vy;q.vy+=q.g;q.t--}
 parts=parts.filter(q=>q.t>0)
 if(mode!='play')return
 for(const k in openV)openV[k]+=((press[k]?1:0)-openV[k])*.3
 const L=keys.ArrowLeft||keys.KeyA,R=keys.ArrowRight||keys.KeyD,
  J=keys.Space||keys.ArrowUp||keys.KeyW||keys.KeyZ,jp=J&&!held.J
 held.J=J
 if(phase=='ready'&&(L||R||jp))phase='roll'
 if(phase=='roll')step(L,R,J,jp)
 else if(phase=='die'){if(++timer>30)finish('dead')}
 else if(phase=='rew'){if(++timer>=40)newTake()}
 else if(phase=='clear')timer++
}

function mx(dx,b0){
 p.x+=dx
 if(hits(p.x,p.y,W,H,b0)){p.x=dx>0?floor((p.x+W-.01)/T)*T-W:(floor(p.x/T)+1)*T;p.vx=0}
}

function step(L,R,J,jp){
 f++
 for(const l of lifts){l.py=l.y;l.y+=max(-3,min(3,(press.c?l.y1:l.y0)-l.y))}
 const b0={x:p.x,y:p.y,w:W,h:H}
 // Ride whatever we stood on: an echo's head, a corpse or a lift.
 let dy=0
 if(p.ride){
  let dx=0
  if(p.ride.l)dy=p.ride.l.y-p.ride.l.py
  else{const e=takes[p.ride.k],a=min(f,len-1),b=min(f-1,len-1);dx=e.x[a]-e.x[b];dy=e.y[a]-e.y[b]}
  mx(dx,b0);p.y+=dy
 }
 const dir=(R?1:0)-(L?1:0)
 if(dir){p.vx=max(-RUN,min(RUN,p.vx+dir*(p.on?1:.6)));p.face=dir}else p.vx*=p.on?.55:.9
 if(p.on)p.coy=6;else p.coy--
 if(jp)p.buf=7;else p.buf--
 if(p.buf>0&&p.coy>0){p.vy=min(0,dy)/2-JV;p.buf=p.coy=0;p.sq=1.25;sfx('jump');dust(4)}
 p.vy=min(12,p.vy+G*(p.vy<0&&!J?2.2:1))
 const was=p.on,fall=p.vy
 p.on=p.ride=0
 mx(p.vx,b0)
 const ob=p.y+H
 p.y+=p.vy
 if(hits(p.x,p.y,W,H,b0)){
  if(p.vy>0){p.y=floor((p.y+H-.01)/T)*T-H;p.on=1}else p.y=(floor(p.y/T)+1)*T
  p.vy=0
 }
 if(p.vy>=0&&!p.on){
  let top=1e9,ref
  const land=(x,w,y,r)=>{if(p.x+W>x+1&&p.x<x+w-1&&ob<=y+.5&&p.y+H>=y&&y<top){top=y;ref=r}}
  for(const b of bodies(f))land(b.x,b.w,b.y,{k:b.k})
  for(const l of lifts)land(l.x,l.w,l.y,{l})
  if(ref){p.y=top-H;p.vy=0;p.on=1;p.ride=ref}
 }
 if(p.on&&!was&&fall>3){p.sq=.78;sfx('land');dust(5)}
 if(p.on&&abs(p.vx)>2&&f%13==0)sfx('step')
 p.sq+=(1-p.sq)*.25
 rec.x[f]=p.x;rec.y[f]=p.y
 rec.s[f]=(p.on?abs(p.vx)>.5?1:0:p.vy<0?2:3)|(p.face>0?8:0)
 // Spikes
 const b={x:p.x+3,y:p.y+2,w:W-6,h:H-2}
 for(let r=floor(p.y/T);r<=floor((p.y+H)/T);r++)for(let c=floor(p.x/T);c<=floor((p.x+W)/T);c++){
  const ch=tile(c,r)
  if(ch=='^'&&over(b,{x:c*T+4,y:r*T+T-12,w:32,h:12})||ch=='v'&&over(b,{x:c*T+4,y:r*T,w:32,h:12}))return die()
 }
 pressCalc()
 const cx=p.x+W/2
 if(cx>ex.x+4&&cx<ex.x+T-4&&p.y<ex.y+T&&p.y+H>ex.y)return clearRoom()
 if(f>=len-1)finish('time')
}

function die(){
 phase='die';timer=0;shake=12;sfx('die')
 rec.s[f]=4|rec.s[f]&8
 burst(p.x+W/2,p.y+H/2,cream,26)
 pressCalc()
}

// Close a take. Failed takes fall and stay; cut takes hold their last pose.
function finish(kind){
 let x=rec.x[f],y=rec.y[f],s=rec.s[f]&8,vy=0
 for(let t=f;t<len;t++){
  if(kind=='dead'){
   if(!hits(x-3,y+H-13,30,14,0,1)){
    y+=vy=min(vy+G,12)
    if(hits(x-3,y+H-14,30,14,0,1)){y=floor((y+H-.01)/T)*T-H;vy=0}
   }
   rec.s[t]=4|s
  }else if(t>f)rec.s[t]=kind=='cut'?5|s:rec.s[f]
  rec.x[t]=x;rec.y[t]=y
 }
 if(takes.length<4){
  takes.push(rec);kept=1
  toast(kind=='dead'?'FAILED TAKE KEPT AS ECHO '+takes.length:'ECHO '+takes.length+' RECORDED')
 }else toast('TAPE FULL · X ERASES THE LAST ECHO')
 if(kind=='cut'){sfx('cut');for(let i=0;i<24;i++){const a=i*TAU/24;parts.push({x:x+W/2,y:y+H/2,vx:cos(a)*4,vy:sin(a)*4,g:0,t:22,c:kept?TR[takes.length-1]:cream,s:3})}}
 rewind()
}
function rewind(){rewF=f;phase='rew';timer=0;sfx('rew')}
function toast(t){msg=t;msgT=150}

function clearRoom(){
 phase='clear';timer=0
 const e=takes.length,score=max(100,1000+400*(par-e)+2*(len-f)),old=best[room]
 result={e,t:f,score,top:!old||score>old.score}
 if(result.top)best[room]={e,t:f,score}
 try{localStorage.overdub=JSON.stringify(best)}catch(x){}
 sfx('clear')
 for(let i=0;i<60;i++)parts.push({x:ex.x+20,y:ex.y,vx:(random()-.5)*9,vy:-random()*9-2,g:.25,t:70+random()*40,c:[...TR,cream][i%5],s:4})
}

// ---------------------------------------------------------------- input
onkeydown=e=>{
 const k=e.code
 if(k.startsWith('Arrow')||k=='Space'||k=='Backspace')e.preventDefault?.()
 if(!keys[k])press1(k)
 keys[k]=1
}
onkeyup=e=>keys[e.code]=0
onblur=()=>keys={}

function press1(k){
 au()
 const go=k=='Space'||k=='Enter'
 if(k=='KeyM'){muted=!muted;if(out)out.gain.value=muted?0:.6;return}
 if(mode=='title'){
  const n=ROOMS.length,mv={ArrowLeft:-1,KeyA:-1,ArrowRight:1,KeyD:1,ArrowUp:-6,KeyW:-6,ArrowDown:6,KeyS:6}[k]
  if(mv){const s=sel+mv;if(s>=0&&s<n&&open(s))sel=s}
  if(go)load(sel)
 }else if(mode=='end'){if(go)mode='title'}
 else if(mode=='pause'){
  if(k=='Escape'||k=='KeyP'||go)mode='play'
  if(k=='KeyQ')mode='title'
 }else if(phase=='clear'){
  if(timer<20)return
  if(go)room+1<ROOMS.length?load(room+1):(mode='end')
  if(k=='KeyR')load(room)
  if(k=='Escape')mode='title'
 }else{
  if(k=='Escape'||k=='KeyP')mode='pause'
  if(phase!='roll'&&phase!='ready')return
  if(k=='KeyC'||k=='Enter')finish('cut')
  if(k=='KeyR'){toast('RETAKE');rewind()}
  if((k=='KeyX'||k=='Backspace')&&takes.length){takes.pop();toast('ECHO '+(takes.length+1)+' ERASED');sfx('erase');rewind()}
 }
}
const open=i=>!i||best[i-1]||best[i]

// ---------------------------------------------------------------- drawing helpers
function R(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function rr(x,y,w,h,r,c){g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill()}
function circ(x,y,r,c){g.beginPath();g.arc(x,y,r,0,TAU);g.fillStyle=c;g.fill()}
function text(t,x,y,s,c=cream,a='center',sp=1){
 g.font='bold '+s+'px Consolas,monospace';g.letterSpacing=sp+'px';g.textAlign=a;g.fillStyle=c;g.fillText(t,x,y)
}
function shadow(x,y){g.globalAlpha=.35;g.beginPath();g.ellipse(x+W/2,y,14,4,0,0,TAU);g.fillStyle='#000';g.fill();g.globalAlpha=1}
function star(x,y,r,c){
 g.beginPath()
 for(let i=0;i<10;i++){const a=i*PI/5-PI/2,q=i%2?r*.45:r;g.lineTo(x+cos(a)*q,y+sin(a)*q)}
 g.fillStyle=c;g.fill()
}
function burst(x,y,c,n){for(let i=0;i<n;i++){const a=random()*TAU,v=random()*5+1;parts.push({x,y,vx:cos(a)*v,vy:sin(a)*v-2,g:.2,t:30+random()*20,c,s:3})}}
function dust(n){for(let i=0;i<n;i++)parts.push({x:p.x+W/2,y:p.y+H,vx:(random()-.5)*3,vy:-random()*1.5,g:.05,t:20,c:'#6b5385',s:3})}

// Static room art is painted once per room.
function prerender(){
 bgc=document.createElement('canvas');bgc.width=1280;bgc.height=640
 g=bgc.getContext('2d')
 const gr=g.createLinearGradient(0,0,0,640)
 gr.addColorStop(0,'#1d1329');gr.addColorStop(1,'#0e0915')
 R(0,0,1280,640,gr)
 const lt=g.createRadialGradient(640,80,0,640,80,700)
 lt.addColorStop(0,'rgba(160,120,220,.13)');lt.addColorStop(1,'rgba(160,120,220,0)')
 R(0,0,1280,640,lt)
 // acoustic foam, barely there
 for(let y=0;y<640;y+=80)for(let x=0;x<1280;x+=80)for(let i=0;i<4;i++){
  const o=(x+y)/80%2
  R(x+(o?i*20+4:4),y+(o?4:i*20+4),o?12:72,o?72:12,'rgba(255,220,255,.022)')
 }
 g.globalCompositeOperation='lighter'
 for(let k=0;k<3;k++){
  const x=120+k*420+room*97%160,lg=g.createLinearGradient(0,0,0,640)
  lg.addColorStop(0,'rgba(190,150,255,.11)');lg.addColorStop(1,'rgba(190,150,255,0)')
  g.beginPath();g.moveTo(x,0);g.lineTo(x+80,0);g.lineTo(x+300,640);g.lineTo(x+140,640);g.fillStyle=lg;g.fill()
 }
 g.globalCompositeOperation='source-over'
 for(let r=0;r<16;r++)for(let c=0;c<32;c++){
  const ch=tile(c,r),x=c*T,y=r*T,e=(a,b)=>tile(c+a,r+b)!='#'
  if(ch=='#'){
   R(x,y,T,T,'#2e2142')
   R(x+3,y+3,T-6,T-6,(c*7+r*3)%5?'#2a1d3c':'#2c1f3f')
   if(e(0,-1)){R(x,y,T,4,'#b394dc');R(x,y+4,T,4,'#634a88')}
   if(e(-1,0))R(x,y,3,T,'#634a88')
   if(e(1,0))R(x+T-3,y,3,T,'#634a88')
   if(e(0,1))R(x,y+T-3,T,3,'#4a3868')
  }
  if(ch=='^'||ch=='v')for(let i=0;i<3;i++){
   g.beginPath()
   const b=ch=='^'?y+T:y,tp=ch=='^'?y+T-15:y+15
   g.moveTo(x+3+i*11.5,b);g.lineTo(x+8.75+i*11.5,tp);g.lineTo(x+14.5+i*11.5,b)
   g.fillStyle='#f4dcc0';g.fill()
  }
 }
 for(const l of lifts){R(l.x+4,l.y1,3,l.y0-l.y1+T,'#2d2a1e');R(l.x+l.w-7,l.y1,3,l.y0-l.y1+T,'#2d2a1e')}
 const vg=g.createRadialGradient(640,330,260,640,330,820)
 vg.addColorStop(0,'#0000');vg.addColorStop(1,'#000a');R(0,0,1280,640,vg)
 g=main
}

// The tape-headed hero. s = pose | facing bit.
function fig(x,y,s,c,a=1,sq=1){
 const pose=s&7,fc=s&8?1:-1,cx=x+W/2,by=y+H
 g.globalAlpha=a
 if(pose==4){
  rr(cx-15,by-13,30,13,4,c)
  R(cx-11,by-10,22,4,ink)
  for(const o of[-5,5]){g.strokeStyle=ink;g.lineWidth=2;g.beginPath();g.moveTo(cx+o-2,by-6);g.lineTo(cx+o+2,by-2);g.moveTo(cx+o+2,by-6);g.lineTo(cx+o-2,by-2);g.stroke()}
  g.globalAlpha=1;return
 }
 g.save();g.translate(cx,by);g.scale(1/sq,sq)
 const ph=x*.22,run=pose==1,air=pose>1&&pose<4
 g.strokeStyle=c;g.lineWidth=4;g.lineCap='round'
 for(const k of[-1,1]){
  const sw=run?sin(ph+(k>0?PI:0))*6:0
  g.beginPath();g.moveTo(k*4,-10);g.lineTo(k*4+sw,air?-4:-2);g.stroke()
 }
 rr(-7,-17,14,9,3,c)
 const hy=-H,ey=hy+11
 rr(-13,hy,26,19,5,c)
 R(-10,hy+3,20,3,'rgba(20,12,28,.35)')
 for(const k of[-1,1]){
  const ex=k*5.5+fc*1.5
  circ(ex,ey,4.6,ink)
  const ang=(run?ph:0)+k,px=cos(ang)*2,py=sin(ang)*2
  circ(ex+fc*1.2+px*.3,ey+py*.3,1.7,c)
 }
 g.restore();g.globalAlpha=1
}

// ---------------------------------------------------------------- frame drawing
function scene(){
 const df=phase=='rew'?round(rewF*(1-(timer/40)**1.6)):f
 g.drawImage(bgc,0,0)
 // exit
 const ep=.6+.4*sin(clock*3)
 g.globalCompositeOperation='lighter'
 for(let i=0;i<9;i++){const a=clock*.25+i*TAU/9;g.beginPath();g.moveTo(ex.x+20,ex.y);g.lineTo(ex.x+20+cos(a-.07)*150,ex.y+sin(a-.07)*150);g.lineTo(ex.x+20+cos(a+.07)*150,ex.y+sin(a+.07)*150);g.fillStyle='rgba(255,241,214,.05)';g.fill()}
 g.globalCompositeOperation='source-over'
 const gl=g.createRadialGradient(ex.x+20,ex.y,4,ex.x+20,ex.y,90)
 gl.addColorStop(0,`rgba(255,241,214,${.25*ep})`);gl.addColorStop(1,'rgba(255,241,214,0)')
 R(ex.x-70,ex.y-90,180,180,gl)
 rr(ex.x+4,ex.y-34,32,74,[16,16,0,0],'#3b2a4e')
 rr(ex.x+8,ex.y-30,24,70,[12,12,0,0],`rgba(255,241,214,${.55+.3*ep})`)
 text('OUT',ex.x+20,ex.y-44,13,cream)
 // pads, doors, lifts
 for(const d of pads){
  const on=press[d.k],c=PC[d.k],cone=g.createLinearGradient(0,d.y+T-70,0,d.y+T)
  cone.addColorStop(0,c+'00');cone.addColorStop(1,c+(on?'80':'30'))
  g.beginPath();g.moveTo(d.x+2,d.y+T-4);g.lineTo(d.x+10,d.y+T-70);g.lineTo(d.x+30,d.y+T-70);g.lineTo(d.x+38,d.y+T-4);g.fillStyle=cone;g.fill()
  R(d.x+1,d.y+T-5,38,5,'#140c1c')
  R(d.x+5,d.y+T-(on?7:12),30,on?3:7,c)
  R(d.x+5,d.y+T-(on?7:12),30,2,'#fff8')
 }
 for(const d of doors){
  const o=openV[d.k]=openV[d.k]||0,c=PC[d.k]
  R(d.x+6,d.y,4,T,'#3b2a4e');R(d.x+30,d.y,4,T,'#3b2a4e')
  const h=T*(1-o)
  g.globalAlpha=.9;R(d.x+11,d.y,18,h,c);g.globalAlpha=1
  for(let i=6;i<h;i+=10)R(d.x+11,d.y+i,18,3,'rgba(20,12,28,.35)')
 }
 for(const l of lifts){
  const c=PC.c
  R(l.x,l.y,l.w,12,c);R(l.x,l.y+12,l.w,4,'#56702a')
  for(let i=8;i<l.w;i+=16)R(l.x+i,l.y+3,8,3,'rgba(20,12,28,.3)')
 }
 // echoes and their future paths
 takes.forEach((e,k)=>{
  if(phase=='ready'||phase=='roll'){
   for(let t=df+8;t<min(len,df+150);t+=8){
    const s=e.s[t];g.globalAlpha=.5*(1-(t-df)/150)
    circ(e.x[t]+W/2,e.y[t]+((s&7)==4?H-7:H/2),2.4,TR[k])
   }
   g.globalAlpha=1
  }
  const b=body(k,df),c=TR[k]
  const gl=g.createRadialGradient(b.px+W/2,b.py+H/2,2,b.px+W/2,b.py+H/2,40)
  gl.addColorStop(0,c+'40');gl.addColorStop(1,c+'00')
  R(b.px-30,b.py-30,84,94,gl)
  const ps=b.s&7
  if(ps<2||ps==5)shadow(b.px,b.py+H)
  if(ps&&ps<4)for(const j of[10,5])if(df>=j)fig(e.x[df-j],e.y[df-j],e.s[df-j],c,j==10?.12:.22)
  fig(b.px,b.py,b.s,c,.88)
  if((b.s&7)!=4)text(k+1,b.px+W/2,b.py-7,12,c)
 })
 // live take
 if(phase=='rew'){if(!kept&&rec.x[df]!=null)fig(rec.x[df],rec.y[df],rec.s[df],cream,.5)}
 else if(phase=='die')fig(p.x,p.y,4|rec.s[f]&8,cream)
 else if(phase!='clear'||timer<8){if(p.on)shadow(p.x,p.y+H);fig(p.x,p.y,rec.s[f]??8,cream,1,p.sq)}
 for(const q of parts){g.globalAlpha=min(1,q.t/20);R(q.x,q.y,q.s,q.s,q.c)}
 g.globalAlpha=1
 // hint
 const hint=ROOMS[room][3].split('|')
 hint.forEach((h,i)=>text(h,640,34+i*26,i?15:19,i?dim:cream,'center',2))
 if(phase=='ready'&&clock%1<.7)text(takes.length?'ECHOES WAIT FOR YOU · MOVE TO ROLL':'MOVE TO ROLL TAPE',p.x+W/2,p.y-18,14,cream)
 if(msgT&&phase!='clear'){g.globalAlpha=min(1,msgT/30);rr(440,96,400,34,17,'#0d0814cc');text(msg,640,119,15,cream);g.globalAlpha=1}
 const bt=clock-loadT
 if(bt<2.4){
  g.globalAlpha=min(1,bt*4,(2.4-bt)*3)
  R(0,262,1280,104,'#0d0814d8')
  for(let k=0;k<4;k++){R(0,262+k*4,1280,3,TR[k]);R(0,354+k*4,1280,3,TR[3-k])}
  text('ROOM '+String(room+1).padStart(2,0),640-(1-min(1,bt*3))**3*300,312,18,dim,'center',8)
  text(ROOMS[room][0],640+(1-min(1,bt*3))**3*300,346,34,cream,'center',8)
  g.globalAlpha=1
 }
 if(phase=='rew'){
  for(let i=0;i<6;i++){const y=random()*600|0,h=6+random()*30|0;g.drawImage(C,0,y,1280,h,(random()-.5)*36,y,1280,h)}
  for(let i=0;i<7;i++){g.globalAlpha=.08+random()*.1;R(0,random()*640,1280,2+random()*14,cream)}
  g.globalAlpha=1
  for(const k of[0,26]){g.beginPath();g.moveTo(1214+k,40);g.lineTo(1214+k,72);g.lineTo(1190+k,56);g.fillStyle=cream;g.fill()}
  text('REWIND',1230,96,14,cream)
 }
}

function hud(){
 const df=phase=='rew'?round(rewF*(1-(timer/40)**1.6)):f
 R(0,640,1280,80,'#0c0712');R(0,640,1280,2,'#3b2a4e')
 text(String(room+1).padStart(2,0),26,694,34,cream,'left',0)
 text(ROOMS[room][0],86,675,16,cream,'left',2)
 text('PAR '+par+' ECHO'+(par==1?'':'ES'),86,701,13,dim,'left',2)
 const x0=340,w=600
 for(let k=0;k<4;k++){
  const y=650+k*17,e=takes[k],live=k==takes.length&&phase!='clear'
  R(x0,y,w,13,'#1b1226')
  text(k+1,x0-12,y+11,11,e?TR[k]:'#4b3a5e')
  const src=e||(live&&phase!='rew'?rec:0)
  if(src){
   g.strokeStyle=e?TR[k]:cream;g.lineWidth=2;g.beginPath()
   const end=e?len:f+1
   for(let t=0;t<end;t+=4)g.lineTo(x0+w*t/len,y+12-max(0,min(1,(620-src.y[t])/560))*11)
   g.stroke()
   if(e){const d=e.s.findIndex(s=>(s&7)>3);if(d>=0){R(x0+w*d/len-1,y,3,13,(e.s[d]&7)==4?'#ff5d73':cream)}}
  }
  if(live&&phase=='roll'&&clock%1<.6)circ(x0+w+12,y+6,4,'#ff5d73')
 }
 R(x0+w*df/len-1,646,2,72,cream)
 text('TAKE '+min(4,takes.length+1)+' / 4',1260,670,16,cream,'right',2)
 text((df/60).toFixed(1)+' / '+(len/60).toFixed(1)+' S',1260,692,13,dim,'right',1)
 text('C CUT · R RETAKE · X ERASE · P PAUSE',1260,712,11,dim,'right',1)
}

function panel(w,h){rr(640-w/2,320-h/2,w,h,18,'#0d0814ee');g.strokeStyle='#3b2a4e';g.lineWidth=2;g.stroke()}

function clearPanel(){
 const r=result,a=min(1,timer/20)
 g.globalAlpha=a
 panel(560,250)
 text('ROOM CLEAR',640,240,34,cream,'center',6)
 const n=r.e
 text(n+' ECHO'+(n==1?'':'ES')+'  ·  PAR '+par,640,286,18,n<=par?'#ffd36b':cream,'center',2)
 if(n<=par)for(let i=0;i<(n<par?2:1);i++)star(640+(i-(n<par?.5:0))*36,322,14,'#ffd36b')
 text((r.t/60).toFixed(2)+' S  ·  SCORE '+r.score+(r.top?'  NEW BEST':''),640,364,16,dim,'center',2)
 text('SPACE '+(room+1<ROOMS.length?'NEXT ROOM':'FINISH')+'  ·  R REPLAY  ·  ESC MENU',640,410,14,cream,'center',2)
 g.globalAlpha=1
}

function pauseScreen(){
 g.fillStyle='#0d0814b0';g.fillRect(0,0,1280,720)
 panel(640,420)
 text('PAUSED',640,170,34,cream,'center',8)
 ;[['ARROWS / WASD','MOVE'],['SPACE / UP / W','JUMP'],['C','CUT · KEEP THIS TAKE AS AN ECHO HERE'],['R','RETAKE · THROW THIS TAKE AWAY'],
  ['X','ERASE THE LAST ECHO'],['M','SOUND '+(muted?'OFF':'ON')],['Q','BACK TO THE TAPE LIST']].forEach(([a,b],i)=>{
  text(a,560,226+i*36,16,'#ffd36b','right',1);text(b,590,226+i*36,16,cream,'left',1)})
 text('P OR ESC TO RESUME',640,494,14,dim,'center',2)
}

// Keyframed figures for the title stage: [time, x, y, pose, jump arc]
const DEMO_E=[[0,120,602,0],[.6,120,602,1],[2.6,816,602,1],[2.65,816,602,5]],
 DEMO_L=[[0,120,602,0],[1.2,120,602,1],[2.8,720,602,1],[3.2,816,568,2,1],[3.5,816,568,0],[3.95,880,506,2,1],[4.7,1100,506,1],[5.3,1100,506,0]]
function kf(K,u){
 let i=0;while(i<K.length-1&&K[i+1][0]<=u)i++
 const a=K[i],b=K[i+1]||a,s=b==a?0:(u-a[0])/(b[0]-a[0])
 return [a[1]+(b[1]-a[1])*s,a[2]+(b[2]-a[2])*s-(b[4]?sin(PI*s)*70:0),(b==a?a:b)[3]|8]
}
function vu(x,y,side){
 rr(x,y,190,112,12,'#1d1428');rr(x+8,y+8,174,74,8,'#f3e6cf')
 const cx=x+95,cy=y+96
 for(let i=0;i<=10;i++){const a=-1+i*.2;g.strokeStyle=i>7?'#ff5d73':'#2a1d3c';g.lineWidth=i%5?1.5:3;g.beginPath();g.moveTo(cx+sin(a)*58,cy-cos(a)*58);g.lineTo(cx+sin(a)*70,cy-cos(a)*70);g.stroke()}
 const l=.25+.6*abs(sin(clock*PI*2+side))**2*(.7+.3*sin(clock*1.7+side)),a=-1+l*2
 g.strokeStyle=ink;g.lineWidth=2.5;g.beginPath();g.moveTo(cx,cy);g.lineTo(cx+sin(a)*72,cy-cos(a)*72);g.stroke()
 text('VU',cx,y+50,13,ink,'center',2);text(side?'R':'L',x+22,y+104,12,dim,'center',0)
 circ(x+170,y+98,5,l>.7?'#ff5d73':'#3b2a4e')
}
function title(){
 const t=clock
 const gr=g.createLinearGradient(0,0,0,720)
 gr.addColorStop(0,'#26163a');gr.addColorStop(.7,'#100a18');gr.addColorStop(1,'#07040b')
 R(0,0,1280,720,gr)
 // stage lights and dust
 g.globalCompositeOperation='lighter'
 for(let k=0;k<4;k++){
  const sx=190+k*300,a=sin(t*.45+k*1.9)*.38,bx=sx+sin(a)*800,by=cos(a)*800,cw=cos(a)*140,sw=sin(a)*140
  const lg=g.createLinearGradient(sx,0,bx,by);lg.addColorStop(0,TR[k]+'40');lg.addColorStop(1,TR[k]+'00')
  g.beginPath();g.moveTo(sx-6,0);g.lineTo(bx-cw,by+sw);g.lineTo(bx+cw,by-sw);g.lineTo(sx+6,0);g.fillStyle=lg;g.fill()
 }
 for(let i=0;i<70;i++)circ((i*197.3+t*(6+i%7*3))%1280,(i*91.7+sin(t*.4+i)*24+700)%640,.8+i%3*.7,`rgba(255,235,220,${.1+.08*sin(t*2+i)})`)
 g.globalCompositeOperation='source-over'
 vu(46,60,0);vu(1044,60,1)
 // the big cassette
 const X=300,Y=20,CW=680,CH=226
 g.save();g.translate(640,Y+CH/2);g.rotate(sin(t*.7)*.01);g.translate(-640,-Y-CH/2)
 rr(X+8,Y+12,CW,CH,26,'#0008')
 rr(X,Y,CW,CH,26,'#3b2b54');rr(X+7,Y+7,CW-14,CH-14,20,'#2c1f41')
 for(const [u,v]of[[22,22],[CW-22,22],[22,CH-22],[CW-22,CH-22]]){circ(X+u,Y+v,7,'#4d3a6a');R(X+u-5,Y+v-1,10,2,'#1d1428')}
 rr(X+34,Y+18,CW-68,124,12,'#f3e6cf')
 for(let k=0;k<4;k++)R(X+34,Y+108+k*7,CW-68,7,TR[k])
 for(let k=3;k>=0;k--){const o=sin(t*1.4-k*.8)*(k+1)*2.6;g.globalAlpha=.9;text('OVERDUB',640+o,Y+96+k*2,82,TR[k],'center',16)}
 g.globalAlpha=1;text('OVERDUB',640,Y+96,82,ink,'center',16)
 text('A SIDE',X+60,Y+40,13,'#8e7ba6','left',2);text('4 TRACKS',X+CW-60,Y+40,13,'#8e7ba6','right',2)
 // window with spinning reels and tape packs
 const wx=X+160,wy=Y+152,ww=360,wh=56
 rr(wx,wy,ww,wh,28,'#120b1a')
 g.save();g.beginPath();g.roundRect(wx,wy,ww,wh,28);g.clip()
 const u=(t/24)%1
 for(const [rx,pk,dir]of[[wx+90,1-u,1],[wx+ww-90,u,-1]]){
  circ(rx,wy+wh/2,18+22*pk,'#5a3a2a');circ(rx,wy+wh/2,18+22*pk-2,'#6e4a34')
  circ(rx,wy+wh/2,14,'#f3e6cf');circ(rx,wy+wh/2,7,'#120b1a')
  for(let i=0;i<6;i++){const a=t*3*dir+i*PI/3;R(rx+cos(a)*10-2,wy+wh/2+sin(a)*10-2,4,4,'#120b1a')}
 }
 R(wx,wy+wh-6,ww,3,'#5a3a2a')
 g.restore()
 g.beginPath();g.moveTo(X+190,Y+CH);g.lineTo(X+214,Y+CH-20);g.lineTo(X+CW-214,Y+CH-20);g.lineTo(X+CW-190,Y+CH);g.fillStyle='#33254a';g.fill()
 for(const o of[250,340,430])circ(X+o,Y+CH-10,5,'#120b1a')
 g.restore()
 text('A FOUR-TRACK PUZZLE PLATFORMER · EVERY TAKE LOOPS BACK AS AN ECHO',640,276,15,'#b8a6cf','center',3)
 // tape cards
 let total=0,stars=0
 ROOMS.forEach((r,i)=>{
  const on=i==sel,x=60+i%6*196,y=296+floor(i/6)*106-(on?5+2*sin(t*4):0),b=best[i],ok=open(i)
  if(b){total+=b.score;stars+=b.e<=r[2]}
  rr(x+4,y+8,180,94,12,'#0006')
  rr(x,y,180,94,12,on?'#4a3768':ok?'#2e2142':'#1d1428')
  if(on){g.strokeStyle=TR[floor(t*4)%4];g.lineWidth=3;g.stroke()}
  rr(x+10,y+9,160,46,6,ok?'#f3e6cf':'#2a1f38')
  R(x+10,y+45,160,5,ok?TR[i%4]:'#3b2a4e')
  text(String(i+1).padStart(2,0),x+20,y+38,24,ok?ink:'#4b3a5e','left',0)
  text(ok?r[0]:'LOCKED',x+56,y+27,11,ok?ink:'#4b3a5e','left',0)
  if(b){text(b.e+' / '+r[2]+' ECHO'+(r[2]==1?'':'S'),x+56,y+40,10,'#8e7ba6','left',0)
   if(b.e<=r[2])star(x+156,y+24,8,'#e0a826')
   if(b.e<r[2])star(x+138,y+24,8,'#e0a826')}
  rr(x+40,y+62,100,24,12,'#120b1a')
  for(const k of[62,118]){circ(x+k,y+74,8,ok?'#f3e6cf':'#2a1f38');for(let j=0;j<3;j++){const a=(on?t*4:0)+j*2.1;R(x+k+cos(a)*4.5-1.5,y+74+sin(a)*4.5-1.5,3,3,'#120b1a')}}
 })
 // the stage: a past take is a step for the next one
 const fl=636,S=t%6.2
 R(0,fl,1280,4,'#b394dc');const sg=g.createLinearGradient(0,fl,0,720);sg.addColorStop(0,'#2c1f41');sg.addColorStop(1,'#07040b');R(0,fl+4,1280,80,sg)
 rr(840,fl-96,300,96,[8,8,0,0],'#2e2142');R(840,fl-96,300,4,'#b394dc')
 const dg=g.createRadialGradient(1124,fl-120,2,1124,fl-120,60);dg.addColorStop(0,'#fff1d670');dg.addColorStop(1,'#fff1d600');R(1060,fl-180,130,120,dg)
 rr(1112,fl-146,24,50,[12,12,0,0],'#fff1d6')
 const rw=S>5.4,uu=rw?5.4*(1-(S-5.4)/.8):S
 const e=kf(DEMO_E,uu),l=kf(DEMO_L,uu)
 fig(e[0],e[1],e[2],TR[0],.9);text(1,e[0]+12,e[1]-7,12,TR[0])
 if(uu<4.9)fig(l[0],l[1],l[2],cream)
 if(rw){for(let i=0;i<6;i++){g.globalAlpha=.1+random()*.1;R(0,fl-110+random()*110,1280,2+random()*8,cream)}g.globalAlpha=1
  for(const k of[0,22])g.beginPath(),g.moveTo(80+k,fl-90),g.lineTo(80+k,fl-62),g.lineTo(60+k,fl-76),g.fillStyle=cream,g.fill()}
 text('← → CHOOSE  ·  SPACE PLAY  ·  M SOUND '+(muted?'OFF':'ON'),640,672,16,cream,'center',2)
 text(stars+' OF '+ROOMS.length+' AT PAR  ·  BEST SCORE '+total,640,700,13,dim,'center',2)
}

function endScreen(){
 title()
 g.fillStyle='#0d0814f2';g.fillRect(0,0,1280,720)
 let total=0,stars=0
 best.forEach((b,i)=>{if(b){total+=b.score;stars+=b.e<=ROOMS[i][2]}})
 text('MASTER TAPE COMPLETE',640,260,46,cream,'center',6)
 text(stars+' OF '+ROOMS.length+' ROOMS AT PAR  ·  SCORE '+total,640,320,20,'#ffd36b','center',2)
 text('BEAT A PAR FOR A SECOND STAR · SOME ROOMS ALLOW IT',640,370,15,dim,'center',2)
 text('SPACE FOR THE TAPE LIST',640,430,16,cream,'center',2)
}

// ---------------------------------------------------------------- audio: a dub groove that gains a part per echo
let A,out,mix,bus,lpf,nb,nt=0,ns=0
const mf=m=>440*2**((m-69)/12)
function au(){
 if(!A){
  A=new AudioContext()
  const cp=A.createDynamicsCompressor(),d=A.createDelay(),fb=A.createGain(),lp=A.createBiquadFilter(),
   cv=A.createConvolver(),rg=A.createGain(),L=A.sampleRate*2.4,ir=A.createBuffer(2,L,A.sampleRate)
  cp.threshold.value=-16;cp.ratio.value=4;cp.connect(A.destination)
  out=A.createGain();out.connect(cp)
  lpf=A.createBiquadFilter();lpf.connect(out)          // muffles the band while the tape waits
  bus=A.createGain();bus.connect(lpf)                   // ducked by the kick
  mix=A.createGain();mix.connect(bus)                   // parts with a dub echo
  d.delayTime.value=.375;fb.gain.value=.4;lp.frequency.value=1500
  mix.connect(d);d.connect(lp);lp.connect(fb);fb.connect(d);lp.connect(bus)
  for(let c=0;c<2;c++){const q=ir.getChannelData(c);for(let i=0;i<L;i++)q[i]=(random()*2-1)*(1-i/L)**4}
  cv.buffer=ir;rg.gain.value=.35;lpf.connect(rg);rg.connect(cv);cv.connect(out)
  nb=A.createBuffer(1,A.sampleRate,A.sampleRate)
  const n=nb.getChannelData(0);for(let i=0;i<n.length;i++)n[i]=random()*2-1
 }
 A.resume();out.gain.value=muted?0:.8
}
// One voice: optional falling low-pass, detune and attack.
function osc(fr,at,d,v,type='triangle',f2,dest=bus,cut,det=0,att=.005){
 const o=A.createOscillator(),e=A.createGain();let n=o
 o.type=type;o.detune.value=det;o.frequency.setValueAtTime(fr,at);if(f2)o.frequency.exponentialRampToValueAtTime(f2,at+d)
 if(cut){n=A.createBiquadFilter();n.frequency.setValueAtTime(cut,at);n.frequency.exponentialRampToValueAtTime(cut/5,at+d);n.Q.value=5;o.connect(n)}
 e.gain.setValueAtTime(0,at);e.gain.linearRampToValueAtTime(v,at+att);e.gain.exponentialRampToValueAtTime(.001,at+d)
 n.connect(e);e.connect(dest);o.start(at);o.stop(at+d+.05)
}
function hiss(at,d,v,fq,q=1,f2,dest=out){
 const s=A.createBufferSource(),b=A.createBiquadFilter(),e=A.createGain()
 s.buffer=nb;s.playbackRate.value=.5+random();b.type='bandpass';b.frequency.setValueAtTime(fq,at);if(f2)b.frequency.exponentialRampToValueAtTime(f2,at+d);b.Q.value=q
 e.gain.setValueAtTime(v,at);e.gain.exponentialRampToValueAtTime(.001,at+d)
 s.connect(b);b.connect(e);e.connect(dest);s.start(at);s.stop(at+d)
}
// Eight bars: Am7 Fmaj7 Cmaj7 G7 Am7 Fmaj7 G7 Em7. Melody in A minor scale steps.
const ROOT=[57,53,48,55,57,53,55,52],QL=['0370','047b','047b','0470','0370','047b','0470','0370'],
 SC=[0,2,3,5,7,8,10],BASS='0..0..1.0.0..1.0',
 MEL='4..2..0.2.3.4...5..4..2.0.....2.4..2..4.6..4..2.3...1...6..5.3..4..2..0.2.3.4..75..4..4.5.4.2...6..5..3.1.3.5...4.......3.2.1...'
function music(){
 if(!A)return
 const play=mode=='play',lay=!play?4:phase!='rew'&&phase!='die'?takes.length:-1,tr=play?[0,3,-2,5][room%4]:0
 lpf.frequency.setTargetAtTime(play&&(phase=='ready'||phase=='die')||mode=='pause'?600:18000,A.currentTime,.1)
 if(nt<A.currentTime)nt=A.currentTime+.05
 while(nt<A.currentTime+.15){
  const at=nt,i=ns%16,bar=floor(ns/16)%8,r=ROOT[bar]+tr,q=[...QL[bar]].map(c=>parseInt(c,16)),m=MEL[ns%128]
  if(lay>=0){
   if(i%8==0||lay>1&&i==10){osc(160,at,.32,.9,'sine',42,lpf);hiss(at,.012,.25,3500,1,0,lpf);bus.gain.setValueAtTime(.45,at);bus.gain.linearRampToValueAtTime(1,at+.22)}
   if(i%2==0)hiss(at,.035,i%4?.07:.035,9000,1.5,0,bus)
   if(i==0)for(const k of q.slice(0,3))osc(mf(r+k),at,2.2,.035,'sawtooth',0,mix,900,k*3-6,.5)
   if(lay>0&&BASS[i]!='.')osc(mf(r-24+(BASS[i]*12)),at,.3,.32,'sawtooth',0,bus,700+300*(i%3))
   if(lay>1){
    if(i==4||i==12){hiss(at,.2,.45,1800,.7,0,i==12?mix:bus);osc(200,at,.12,.25,'triangle',150)}
    if(i%4==2)for(const k of q)osc(mf(r+12+k),at,.14,.03,'square',0,mix,2600)
   }
   if(lay>2){osc(mf(r+24+q[i%4]+(i>7?12:0)),at,.12,.035,'square',0,mix,3000);if(i%4==2)hiss(at,.16,.04,7000,1,0,bus)}
   if(lay>3&&m!='.'){const n=69+tr+SC[m%7]+12*floor(m/7);osc(mf(n),at,.55,.09,'triangle',0,mix,0,4,.01);osc(mf(n+12),at,.3,.025,'sine',0,mix)}
  }
  nt+=.125;ns++
 }
}
function sfx(n){
 if(!A)return
 const t=A.currentTime,o=(f,d,v,ty,f2,tt=t)=>osc(f,tt,d,v,ty,f2,out)
 if(n=='jump'){o(260,.14,.09,'square',620);hiss(t,.06,.05,3000)}
 if(n=='land'){o(110,.12,.25,'sine',45);hiss(t,.07,.12,500)}
 if(n=='step')hiss(t,.025,.05,2200,2)
 if(n=='on'){o(mf(81),.18,.1,'triangle');o(mf(88),.3,.1,'triangle',0,t+.07);hiss(t,.25,.08,900,1,3000)}
 if(n=='off'){o(mf(84),.18,.08,'triangle');o(mf(76),.25,.08,'triangle',0,t+.07)}
 if(n=='die'){o(420,.7,.25,'sawtooth',22);o(210,.7,.2,'square',15);hiss(t,.35,.35,1400,.5,150)}
 if(n=='rew'){hiss(t,.7,.25,400,3,5000);o(150,.65,.06,'sawtooth',1100);for(let k=0;k<5;k++)o(900+k*200,.05,.04,'square',300,t+k*.12)}
 if(n=='cut'){hiss(t,.05,.3,300,1);o(mf(93),.08,.09,'square');o(mf(88),.14,.09,'square',0,t+.08)}
 if(n=='erase')o(440,.25,.12,'square',90)
 if(n=='clear')[0,3,7,10,14,19].forEach((k,i)=>{osc(mf(69+k),t+i*.08,.8,.12,'triangle',0,mix);osc(mf(81+k),t+i*.08,.5,.04,'sine',0,mix)})
}

// ---------------------------------------------------------------- main loop
let last=0,acc=0
function frame(ms){
 acc+=min(100,ms-last);last=ms
 while(acc>16){acc-=1000/60;if(mode!='pause')tick()}
 g.save()
 if(shake>.5)g.translate((random()-.5)*shake,(random()-.5)*shake)
 if(mode=='title')title()
 else if(mode=='end')endScreen()
 else{
  scene();hud()
  if(phase=='clear')clearPanel()
  if(mode=='pause')pauseScreen()
 }
 g.restore()
 music()
 requestAnimationFrame(frame)
}
requestAnimationFrame(frame)
