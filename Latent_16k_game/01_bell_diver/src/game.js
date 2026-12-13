// Bell Diver / Astra for Latent
const canvas=document.querySelector('canvas'), g=canvas.getContext('2d'),
 {sin,cos,abs,min,max,PI,hypot,random,floor}=Math, tau=2*PI,
 white='#fff6d8',mint='#73ffe1',gold='#ffbb39',pink='#ff587d',ink='#03152b'
let seed=1
function rand(){return (seed=seed*16807%2147483647)/2147483647}
function save(x=0,y=0,s=1,h=s){g.save();g.translate(x,y);g.scale(s,h)}
function restore(){g.restore()}
function fill(c){g.fillStyle=c;g.fill()}
function stroke(c,w){g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function oval(x,y,r,c,h=r,a=0){
 g.beginPath();g.ellipse(x,y,r,h,a,0,tau);fill(c)
}
function line(c,w,...p){
 g.beginPath()
 for(let i=0;i<p.length;i+=2)g.lineTo(p[i],p[i+1])
 stroke(c,w)
}
function poly(c,...p){line(c,.5,...p);fill(c)}
function grad(y,h,...colors){
 let a=g.createLinearGradient(0,y,0,y+h)
 colors.forEach((c,i)=>a.addColorStop(i/(colors.length-1),c))
 return a
}
function glow(x,y,r,c){
 let a=g.createRadialGradient(x,y,0,x,y,r)
 a.addColorStop(0,c);a.addColorStop(1,c.slice(0,7)+'00')
 rect(x-r,y-r,2*r,2*r,a)
}
function label(t,x,y,size,c=white,align='center',face='monospace'){
 g.fillStyle=c;g.font='900 '+size+'px '+face;g.textAlign=align;g.fillText(t,x,y)
}
function badge(t,x,y,w,c){
 g.beginPath();g.roundRect(x-w/2,y-24,w,36,18);fill(c)
 label(t,x,y,18,ink)
}
g.lineJoin=g.lineCap='round'
let audio,master,muted=false,beat=0,next=0
function tone(n,d=.3,v=.08,type='sine',delay=0,bend=0){
 if(!audio||muted)return
 let start=audio.currentTime+delay,o=audio.createOscillator(),a=audio.createGain()
 o.type=type;o.frequency.value=440*2**((n-69)/12)
 o.frequency.exponentialRampToValueAtTime(o.frequency.value*2**(bend/12),start+d)
 a.gain.setValueAtTime(0,start)
 a.gain.linearRampToValueAtTime(v,start+min(.025,d/4))
 a.gain.exponentialRampToValueAtTime(.0001,start+d)
 o.connect(a);a.connect(master);o.start(start);o.stop(start+d)
}
function chime(n){[0,7,12,16].forEach((a,i)=>tone(n+a,.8,.11,'sine',i*.085))}
function music(){
 if(!audio||audio.currentTime<next)return
 next=audio.currentTime+(air<20?.145:.19)
 let i=beat++%64,root=[38,34,41,36][i>>4]
 if(!(i%8)){
 tone(root,2,.14,'triangle')
 for(let j of [12,19,26])tone(root+j,2.6,.049,'sine',j*.01)
 }
 if(i%4==2)tone(root+12,.28,.05,'triangle')
 percussion(i,root)
 if(i%2==0||found.length)tone(root+[24,31,36,38,31,24,19,31,36,43,38,31,26,31,36,31][i%16],.68,.041)
 if(air<20&&i%4==0)tone(81,.16,.09)
}
let mode='title',keys={},clock=0,t=0,stage=0,depth,air,x,y,vx,vy,dir,cam,
 babies,found=[],jellies,rocks,airpods,particles=[],rings=[],trail=[],inv,cool,shake,
 score=0,bank=0,message='',notice=0,best=0,combo=0,pearls,currents,hunter,ending=0,perfect,record=0
try{best=+localStorage.bellDiver||0}catch{}
const names=['THE NURSERY','SUNKEN SPIRES','MIDNIGHT TRENCH']
function center(z){return 640+104*sin(z*.004+stage)*min(1,z/500)}
function half(z){return 460-25*stage+42*cos(z*.006)}
function edge(z,s){return center(z)+s*half(z)}
function say(m){message=m;notice=2.3}
function dive(){
 mode='play';t=cam=vx=vy=inv=cool=shake=combo=0;air=100;x=640;y=148;dir=1
 depth=2100+stage*850;score=bank;perfect=true;ending=0
 pearls=[];currents=[]
 hunter={x:490,y:900,state:0,timer:0,d:1}
 found=[];trail=[];babies=[];jellies=[];rocks=[];particles=[];rings=[];airpods=[]
 for(let i=0;i<3+stage;i++){
 let z=490+i*(depth-680)/(2+stage),s=i%2?1:-1
 pearls.push({x:edge(z-128,-s)+s*72,y:z-128})
 if(stage&&i)currents.push({y:z-205,d:s})
 babies.push({x:center(z)+s*235,y:z})
 if(i<2+stage)rocks.push({x:center(z)+s*12,y:z+300,r:100+stage*13})
 airpods.push({x:edge(z+140,-s)+s*90,y:z+140})
 }
 for(let i=0;i<5+stage*3;i++){
 let z=620+i*(depth-770)/(4+stage*3)
 jellies.push({x:center(z),y:z,z,phase:i*4,stun:0})
 }
 say(['PING NEAR THE LITTLE SQUIDS','WATCH THE CROSSCURRENTS','SONAR ATTRACTS THE ANGLER'][stage]);notice=4
 chime(50)
}
function press(k){
 if(k=='KeyR'&&mode=='pause'){dive();return}
 if(!['Space','Enter','KeyP','Escape','KeyM'].includes(k))return
 if(!audio){audio=new AudioContext();master=audio.createGain();master.gain.value=.65;let limiter=audio.createDynamicsCompressor()
 master.connect(limiter);limiter.connect(audio.destination)
 ocean()}
 audio.resume()
 if(k=='KeyM'){muted=!muted;master.gain.value=muted?0:.65;return}
 if(k=='KeyP'||k=='Escape'){
 if(mode=='play')mode='pause'
 else if(mode=='pause')mode='play'
 keys={};return
 }
 if(k!='Space'&&k!='Enter')return
 if(mode=='win'&&ending<.6)return
 if(mode=='title'||mode=='win'){bank=stage=0;dive()}
 else if(mode=='clear'){stage++;bank=score;dive()}
 else if(mode=='lost')dive()
 else if(mode=='pause')mode='play'
 else if(!cool){
 if(stage==2&&hunter.state==0&&abs(hunter.y-y)<560){
 hunter.state=1;hunter.timer=1.35;hunter.tx=x;hunter.ty=y
 tone(41,1.3,.14,'triangle',0,17)
 }
 cool=2.4;rings.push({x,y,r:0})
 tone(79,1,.17,'sine',0,-2);tone(79,1,.07,'sine',.22,-2)
 }
}
onkeydown=e=>{
 if(e.ctrlKey||e.altKey||e.metaKey)return
 if(e.code=='Space'||e.code.startsWith('Arrow'))e.preventDefault()
 if(!e.repeat)press(e.code)
 keys[e.code]=1
}
onkeyup=e=>keys[e.code]=0
onblur=()=>{keys={};if(mode=='play')mode='pause'}
function burst(x,y,c,n=18){
 for(let i=0;i<n;i++){
 let a=random()*tau,v=random()*170
 particles.push({x,y,c,vx:v*sin(a),vy:v*cos(a),life:.4+random()*.6})
 }
}
function update(dt){
 music();ambience();t+=dt
 inv=max(0,inv-dt);shake=max(0,shake-dt);cool=max(0,cool-dt);notice-=dt
 air-=dt*(1.55-stage*.15)
 let dx=(keys.KeyD||keys.ArrowRight||0)-(keys.KeyA||keys.ArrowLeft||0),
 dy=(keys.KeyS||keys.ArrowDown||0)-(keys.KeyW||keys.ArrowUp||0),n=max(1,hypot(dx,dy))
 if(dx)dir=Math.sign(dx)
 vx+=(dx*320/n-vx)*dt*6;vy+=(dy*320/n-vy)*dt*6
 for(let c of currents)if(abs(c.y-y)<95)x+=dt*c.d*(160+40*cos(3*t))
 x+=vx*dt;y=min(depth,max(84,y+vy*dt))
 for(let a of rocks){
 let d=hypot(x-a.x,y-a.y)
 if(d<a.r+25){x=a.x+(x-a.x)*(a.r+25)/d;y=a.y+(y-a.y)*(a.r+25)/d}
 }
 x=max(edge(y,-1)+37,min(edge(y,1)-37,x))
 cam=max(0,min(depth-546,cam+(y+vy*.38-360-cam)*dt*5))
 if(random()<dt*22)particles.push({x:x-dir*42,y:y+random()*12-6,c:mint,vx:-dir*70,vy:-32,life:.72})
 for(let p of particles){p.x+=p.vx*dt;p.y+=p.vy*dt;p.life-=dt}
 particles=particles.filter(p=>p.life>0)
 for(let r of rings){
 r.r+=dt*370
 for(let b of babies)if(!found.includes(b)&&hypot(r.x-b.x,r.y-b.y)<r.r){
 found.push(b);burst(b.x,b.y,gold);chime(55+found.length*2);score+=500
 say(found.length==babies.length?'ALL ABOARD!  RETURN TO THE BUOY':found.length+' / '+babies.length+'  RESCUED')
 }
 for(let j of jellies)if(hypot(r.x-j.x,r.y-j.y)<r.r+35&&j.stun<2){
 j.stun=3;burst(j.x,j.y,mint,8);tone(47,.28,.06,'triangle',0,10)
 }
 }
 rings=rings.filter(r=>r.r<255)
 for(let j of jellies){
 j.stun=max(0,j.stun-dt)
 if(!j.stun){
 j.phase+=dt*(.72+stage*.18)
 j.x=center(j.z)+sin(j.phase)*275;j.y=j.z+44*sin(j.phase*2)
 if(hypot(j.x-x,j.y-y)<57&&!inv){
 damage(14,'STUNG!')
 }
 }
 }
 if(stage==2)hunt(dt)
 for(let p of pearls)if(!p.used&&hypot(p.x-x,p.y-y)<46){
 p.used=true;combo++;score+=combo*200
 chime(68);burst(p.x,p.y,white);say('PEARL  x'+combo+'   +'+combo*200)
 }
 for(let a of airpods)if(!a.used&&hypot(a.x-x,a.y-y)<57&&air<96){
 air=min(100,air+24);a.used=true;burst(a.x,a.y,mint);tone(62,.42,.15,'sine',0,19);score+=100;say('+24 AIR')
 }
 let prev=trail[0]
 if(!prev)trail.unshift({x,y})
 else{
 let distance=hypot(x-prev.x,y-prev.y)
 for(let d=5;d<=distance;d+=5)trail.unshift({x:prev.x+(x-prev.x)*d/distance,y:prev.y+(y-prev.y)*d/distance})
 }
 trail.length=min(90,trail.length)
 found.forEach((b,i)=>{
 let p=trail[min(trail.length-1,12+i*9)]
 let idle=max(0,1-hypot(vx,vy)/130)
 b.x+=(p.x-b.x+idle*13*sin(t*3+i))*dt*6;b.y+=(p.y-b.y+idle*18*cos(t*3+i))*dt*6
 })
 if(air<=0){mode='lost';tone(43,2,.25,'triangle',0,-16)}
 else if(found.length==babies.length&&y<175&&abs(x-640)<115){
 mode=stage==2?'win':'clear';record=score-bank+floor(air)*10+(perfect?500:0)
 score=bank+record;chime(62);if(stage==2)cadence();best=max(score,best)
 try{localStorage.bellDiver=best}catch{}
 }
}

// Backlit water, shafts of light and schools of fish
function water(z){
 rect(0,0,1280,720,grad(0,720,'#087f98','#074069','#061630'))
 glow(428,15,710,'#43efd38c')
 g.globalCompositeOperation='lighter'
 for(let i=0;i<24;i++){
 let u=(i*173)%1700+40*sin(clock*.26+i)
 poly(grad(0,630,'#bfffff12','#89ffff00'),u,-5,u+22+25*sin(i),-5,u-235,650,u-331,650)
 }
 g.globalCompositeOperation='source-over'
 seed=333
 for(let i=0;i<32;i++){
 let u=rand()*1420-70,v=390+rand()*380-z*.045
 poly('#05335180',u-120,750,u-28,v+33,u,v,u+34,v+17,u+80,750)
 }
 for(let i=0;i<36;i++){
 let u=((i%3)*510+rand()*240+clock*35)%1720-220,v=130+(i%3)*188+rand()*89+8*sin(i+clock)-z*.07
 save(u,v,.5+rand()*.8)
 oval(0,0,11,'#04294888',4)
 poly('#04294888',-6,0,-15,-5,-15,5);restore()
 }
 for(let i=0;i<340;i++){
 let u=rand()*1280,v=((rand()*800-clock*(rand()*19+4)-z*.7)%800+800)%800-30
 oval(u+8*sin(i+clock),v,rand()*2.2,'#b2ffff66')
 }
 rect(0,0,1280,720,'rgba(6,1,43,'+min(.56,z/5200)+')')
}
function coral(x,y,size,c){
 save(x,y,size);g.rotate(sin(x)*.55)
 function branch(n){
 let h=10+n*4
 line(c,n*2,0,0,1,-h)
 if(n>1)for(let s of [-1,1]){
 save(1,-h+3);g.rotate(s*(.29+rand()*.48));branch(n-1);restore()
 }else oval(1,-h,2.6,white)
 }
 branch(4);restore()
}
function reef(s,z,title){
 for(let layer=0;layer<3;layer++){
 seed=45+layer+s
 let c=['#06516a','#062f4b','#021229'][layer]
 let at=v=>title?(s<0?50:1210)-s*(75*sin(v*.009)+.27*max(0,v-380)):edge(v,s)
 let pts=[s*1600,-50]
 for(let i=-6;i<180;i++){
 let v=i*27,u=at(v)-s*((2-layer)*37+rand()*24)
 if(v<z-160||v>z+930)continue
 pts.push(u,v-z)
 }
 poly(c,...pts,s*1600,810)
 for(let i=2;i<pts.length;i+=2){
 let u=pts[i],v=pts[i+1]
 seed=5000+Math.round(v+z+270)*7531+layer
 let sz=rand()
 oval(u+s*22,v,28,c,20+sz*25,s*sz)
 if(sz>.55&&layer!=1)coral(u+s*7,v,sz*.67,layer?'#0c6171':'#15969a')
 if(layer==2){
 for(let j=0;j<7;j++){
 let a=rand(),r=rand()
 oval(u+s*(a*120+18),v+r*28,3+r*5,'#0b3347',3,r)
 }
 if(sz>.84)coral(u+s*26,v,.4+sz*.33,'#f3526e')
 if(sz<.35){
 glow(u,v,44,'#10ffdf55')
 for(let j=0;j<6;j++)oval(u+s*rand()*32,v+rand()*20,rand()*3,mint)
 }
 }
 }
 }
}
function jelly(u,v,size,stun=0){
 save(u,v,size)
 let a=clock*3+u*.002,b=sin(a),c=stun?mint:pink
 glow(0,0,112,c+'55')
 save(0,0,1+.07*b,1-.08*b)
 for(let i=-4;i<=4;i++){
 let points=[],len=70+37*cos(i*4)
 for(let j=0;j<=len;j+=3)
 points.push(i*8+j*.14*sin(a-j*.078+i)+j*.17,j)
 line(grad(0,len,c,c+'33'),i%2?2:4,...points)
 }
 g.beginPath();g.moveTo(-44,7)
 g.bezierCurveTo(-45,-59,45,-59,44,7)
 g.quadraticCurveTo(0,25,-44,7)
 fill(grad(-43,21+43,stun?'#aaffff':'#ffb398',c+'e0','#69147077'))
 stroke(c,2)
 for(let i=-3;i<=3;i++){
 g.beginPath();g.moveTo(0,-39);g.quadraticCurveTo(i*15,-28,i*12,6)
 stroke('#ffe5de55',1)
 oval(i*12,6+2*cos(i),7,c,4)
 }
 oval(-14,-29,10,'#ffffffaa',3,-.48)
 for(let i of [-1,1])oval(i*10,-8,3,ink,stun?1:6)
 if(stun)for(let j=0;j<3;j++)oval(31*cos(clock*5+j*2.1),-50+6*sin(clock*5+j*2.1),4,white)
 restore();restore()
}
function squid(u,v,size){
 save(u,v+sin(clock*4+u)*4,size)
 glow(0,0,65,'#ffc75269')
 for(let i=-2;i<=2;i++)line(gold,5,i*6,4,i*6+3*sin(clock*6+i),18,i*7+4*sin(clock*6+i),22)
 for(let s of [-1,1])oval(s*15,-5,9,gold,5,s*.66)
 oval(0,-3,17,grad(-26,38,white,'#ffec8c',gold),21)
 for(let s of [-1,1]){
 oval(s*7,-2,3,ink,4);oval(s*11,4,3,pink,1.5)
 }
 restore()
}
function sub(u,v,size,d,tilt){
 save(u,v,size*d,size);g.rotate(tilt)
 save(40,0);g.rotate(-PI/2)
 poly(grad(0,310,'#fffacd70','#ffffd100'),-6,0,6,0,95,320,-95,320)
 restore()
 line(ink,5,-12,-15,-12,-37,-3,-37)
 oval(-2,-37,4,pink);glow(-2,-37,16,'#ff3557cc')
 rect(-31,-6,-16,12,ink)
 oval(-47,0,4,gold,15*cos(clock*20)**2+2)
 poly('#ef6337',-40,-23,-16,-15,-20,17,-40,21)
 rect(-26,18,44,10,ink)
 line('#97d6c6',4,-30,29,25,29,30,26)
 oval(0,0,41,grad(-24,48,'#fffa94',gold,'#f67823','#a73924'),25)
 stroke(ink,2)
 oval(16,-1,22,ink,23)
 oval(16,-1,18,grad(-18,37,mint,'#147790',ink))
 oval(13,-9,10,'#ffffff99',4,-.55)
 for(let s of [-1,1])oval(19+s*6,2,2,white,4)
 line('#fffbbe',2,-26,-13,-19,-16,-11,-17)
 for(let i=0;i<8;i++)oval(16+20*cos(i*PI/4),-1+21*sin(i*PI/4),1,'#93b7b9')
 for(let i=0;i<3;i++)line(ink,3,-24+6*i,-4,-24+6*i,5)
 oval(39,0,4,white,7);glow(42,0,32,'#ffff94cc')
 restore()
}
function title(){
 water(0)
 reef(-1,0,true);reef(1,0,true)
 bubbles()
 jelly(1008,234+14*sin(clock),3.7)
 jelly(790,154+12*cos(clock),1.05)
 jelly(1130,473+9*cos(clock),.83)
 squid(599,533,1.32);squid(678,492,1.09)
 sub(806,420+9*sin(clock),2.16,1,-.28+.06*sin(clock))
 save(139,121);g.rotate(-.08);g.transform(1,0,-.15,1,0,0)
 label('L A T E N T    /    A R C A D E    0 1',12,0,17,mint,'left')
 for(let i=0;i<2;i++){
 for(let j=14;j>=0;j-=2)label(i?'DIVER':'BELL',0,143+i*142+j,181,j?j>8?ink:'#15506a':i?gold:white,'left','Arial Black,Arial')
 }
 restore()
 label('Find the squidlings. Bring them home.',154,485,21,white,'left')
 badge('SPACE   /   DIVE',287,555,266,mint)
 label(best?'BEST  '+best:'P   /   FIELD GUIDE IN GAME',287,607,16,best?gold:mint)
 label('WASD / ARROWS   Swim      SPACE   Sonar      P   Pause      M   '+(muted?'Unmute':'Mute'),640,680,18)
}

function scene(){
 water(cam)
 if(stage)atmosphere()
 
 if(stage==1)ruins()
 save(random()*shake*17,random()*shake*17)
 reef(1,cam,false);reef(-1,cam,false)
 save(0,-cam)
 for(let c of currents)flow(c)
 let home=found.length==babies.length
 if(cam<200){
 rect(0,-40,1280,84,'#69dfd5')
 for(let i=0;i<130;i++)oval(i*10,44+4*sin(clock*2+i*.18),10,'#9bffe6',4)
 boat()
 glow(640,96,164,home?'#7affdbaa':'#ffffff33')
 line(white,3,640,40,640,100)
 oval(640,91,34,pink,16);rect(628,77,24,28,white)
 badge(home?'DOCK HERE':'HOME',640,146,home?136:88,home?mint:white)
 }
 if(cam>depth-800){
 rect(0,depth+48,1280,200,ink)
 for(let i=0;i<40;i++){
 oval(i*34,depth+60,43,ink,29+12*sin(i))
 if(i%4==0)coral(i*34,depth+51,.77,'#0c6171')
 }
 }
 for(let a of rocks){
 save(a.x,a.y,a.r/100)
 oval(0,0,100,grad(-100,150,'#197581',ink))
 for(let i=0;i<42;i++){
 let u=sin(i*7.9),v=cos(i*7.9)
 oval(u*83,v*83,18,ink,17)
 oval(u*64,v*64,18,'#07213c',34,i)
 if(i%4==0)oval(u*93,v*93,3,mint)
 }
 fossil()
 restore()
 }
 for(let p of pearls)if(!p.used)pearl(p)
 for(let a of airpods)if(!a.used){
 let u=a.x,v=a.y
 glow(u,v,70,'#55ffdf70')
 for(let i=0;i<6;i++)oval(u+sin(i+clock)*14,v-(i*11+clock*20)%69,2+i%4,mint+'66')
 oval(u,v,26,'#033f55');stroke(mint,3);label('+O2',u,v+7,20,mint)
 }
 for(let j of jellies)if(abs(j.y-cam-360)<520)jelly(j.x,j.y,1,j.stun)
 for(let b of babies){
 let ok=found.includes(b)
 squid(b.x,b.y,ok?.79:1.12)
 if(!ok){
 label(hypot(b.x-x,b.y-y)<255?'SPACE':'!',b.x,b.y-44,20,gold)
 }
 }
 for(let p of particles){
 oval(p.x,p.y,5*p.life,p.c+'77')
 oval(p.x-p.life,p.y-p.life,p.life,white)
 }
 for(let r of rings){
 oval(r.x,r.y,r.r,'#50ffe016');stroke(mint,3)
 oval(r.x,r.y,r.r*.87,'#50ffe008');stroke('#ffffff55',1)
 }
 if(cool){
 g.beginPath();g.arc(x,y,56,-PI/2,-PI/2+tau*(1-cool/2.4));stroke(mint,3)
 }
 if(!cool){g.setLineDash([3,14]);oval(x,y,255,'#ffffff02');stroke('#99ffe75c',2);g.setLineDash([])}
 if(stage==2)angler(hunter)
 if(!inv||floor(inv*9)%2)sub(x,y,1,dir,vy*.001)
 let target=home?{x:640,y:115}:babies.filter(b=>!found.includes(b)).sort((a,b)=>hypot(a.x-x,a.y-y)-hypot(b.x-x,b.y-y))[0]
 if(hypot(target.x-x,target.y-y)>225){
 save(x,y);g.rotate(Math.atan2(target.y-y,target.x-x))
 poly(home?mint:gold,90,0,73,-10,78,0,73,10);restore()
 }
 restore();restore()
 rect(0,0,1280,102,grad(0,102,ink,'#03152b00'))
 instruments()
 label('O2',43,47,24,mint)
 rect(71,31,190,14,ink);rect(71,31,1.9*max(0,air),14,air<25?pink:mint)
 label(Math.ceil(max(0,air)),295,46,22)
 label('DIVE 0'+(stage+1)+'   /   '+names[stage],640,46,20)
 label('SQUIDS  '+found.length+' / '+babies.length,975,46,22,gold)
 label(String(score).padStart(6,'0'),1200,46,24)
 rect(0,628,1280,92,grad(628,92,'#03152b00',ink))
 label('SONAR',67,686,20)
 rect(113,673,130,10,ink);rect(113,673,130*(1-cool/2.4),10,mint)
 label(floor(max(0,y-100)/10)+' m',1190,686,21)
 label(notice>0?message:air<20?'LOW AIR   /   FIND +O2':home?'FOLLOW THE GREEN ARROW HOME':'SPACE   /   CALL SQUIDS + STUN JELLIES',640,686,19,air<20?pink:white)
 if(muted)label('MUTED',1075,686,16)
 if(mode=='pause'){guide();return}
 if(mode!='play'){
 rect(0,0,1280,720,'#010a20c9')
 let lost=mode=='lost'
 for(let i=0;i<found.length;i++)squid(640+(i-(found.length-1)/2)*70,184,1.3)
 label(lost?'OUT OF AIR':'SAFE ASHORE',640,321,81,lost?pink:gold,'center','Arial Black,Arial')
 label(lost?'Ping before a jelly touches you. Blue bubbles restore air.':'SCORE  '+score+'     /     BEST  '+best,640,386,22)
 if(!lost)label('DIVE  +'+record+'     '+pearls.filter(p=>p.used).length+'/'+pearls.length+' PEARLS'+(perfect?'     UNHURT +500':''),640,430,18,mint)
 badge('SPACE   /   '+(lost?'RETRY DIVE':'NEXT DIVE'),640,487,328,mint)
 }
}
let previous=0
function frame(ms){
 let dt=min(.05,(ms-previous)/1000);previous=ms
 if(mode!='pause')clock+=dt
 if(sea&&mode!='play')sea.gain.value=0
 if(mode=='title')title()
 else if(mode=='win'){ending+=dt;reunion()}
 else{
 if(mode=='play'){let steps=Math.ceil(dt*90);for(let i=0;i<steps&&mode=='play';i++)update(dt/steps)}
 scene()
 }
 requestAnimationFrame(frame)
}
requestAnimationFrame(frame)

// Optional pearl chains and a clean-dive bonus reward risky detours.
function damage(n,msg){
 if(inv)return
 perfect=false;inv=2;air-=n;shake=.35;combo=0;burst(x,y,pink)
 tone(52,.55,.09,'sawtooth',0,-30);say(msg+'   -'+n+' AIR')
}
function pearl(p){
 save(p.x,p.y+4*sin(clock*2+p.y))
 glow(0,0,49,'#ffbaff99')
 oval(0,0,13,grad(-13,26,white,'#ffbcee','#9966ff'))
 stroke(white,1)
 oval(-4,-5,4,white)
 g.rotate(clock*.8)
 for(let i=0;i<4;i++){poly(white,-3,-18,0,-28-4*sin(clock*5),3,-18);g.rotate(PI/2)}
 restore()
}
function instruments(){
 let height=454
 // Depth strip marks both rescues and optional pearls.
 save(1233,128)
 rect(-18,-16,36,height+32,'#02122b99')
 line('#338da6',2,0,0,0,height)
 for(let b of babies)if(!found.includes(b))oval(0,b.y/depth*height,5,gold)
 for(let p of pearls)if(!p.used)oval(9,p.y/depth*height,3,'#ffbcee')
 let z=y/depth*height
 poly(white,-16,z-6,-4,z,-16,z+6)
 restore()
 if(combo)label('PEARL  x'+combo,113,89,18,'#ffbcee')
 if(stage==2&&hunter.state==1)badge('ANGLER!  MOVE',640,98,215,pink)
}
function flow(c){
 if(abs(c.y-cam-360)>475)return
 save(center(c.y),c.y,c.d,1)
 rect(-440,-95,880,190,grad(-95,190,'#2bfaff00','#2bfaff29','#2bfaff00'))
 seed=c.y+1
 for(let i=0;i<45;i++){
 let u=(rand()*860+t*(230+rand()*120))%860-430,v=rand()*174-87
 line('#94fffb55',1+rand()*2,u,v,u+18+rand()*26,v)
 }
 for(let i=-1;i<=1;i++)for(let j=0;j<3;j++){
 let u=i*213+j*18+18*sin(t*3)
 line('#a0fffa66',4,u,-12,u+11,0,u,12)
 }
 restore()
}
function hunt(dt){
 let h=hunter
 h.timer-=dt
 if(!h.state){
 // Track the sub at a distance until the next ping.
 h.y+=dt*(y+210-h.y)*.65
 h.x=center(h.y)+sin(t*1.1)*256;h.d=cos(t*1.1)>0?1:-1
 }else if(h.state==1){
 h.d=h.tx<h.x?-1:1
 if(h.timer<=0){
 h.state=2;h.timer=.52;h.vx=(h.tx-h.x)/.49;h.vy=(h.ty-h.y)/.49
 tone(58,.55,.14,'triangle',0,-36)
 }
 }else if(h.state==2){
 h.x+=h.vx*dt;h.y+=h.vy*dt
 if(hypot(h.x-x,h.y-y)<77)damage(19,'BITTEN!')
 if(h.timer<=0){h.timer=2;h.state=3}
 }else{
 h.y+=dt*95
 h.x+=dt*2*(center(h.y)+sin(t*1.1)*256-h.x)
 if(h.timer<=0)h.state=0
 }
}
function angler(h){
 let warn=h.state==1
 if(warn){
 g.setLineDash([6,9]);line(pink,3,h.x,h.y,h.tx,h.ty);g.setLineDash([])
 oval(h.tx,h.ty,40+h.timer*45,'#ff496930');stroke(pink,3)
 for(let s of [-1,1])line(pink,4,h.tx+23*s,h.ty,h.tx+39*s,h.ty)
 }
 save(h.x,h.y,h.d,1)
 let c=warn||h.state==2?pink:'#b884ff'
 glow(0,0,164,c+'65')
 poly('#151138',-42,0,-103,-41+12*sin(t*5),-92,5,-105,39+12*sin(t*5))
 oval(0,0,69,grad(-48,96,'#584290','#100e32',ink),48)
 stroke(c,2)
 for(let i=-2;i<3;i++)oval(-32+i*9,-4+4*sin(i),2.5,c)
 line(c,3,7,-42,15,-69,44,-86,72,-80,80,-61)
 oval(80,-58,9,white);glow(80,-58,55,c)
 oval(28,-24,13,c);oval(32,-24,7,ink);oval(29,-27,3,white)
 oval(38,13,35,ink,h.state==2?27:17)
 for(let i=0;i<5;i++){
 let u=11+i*12
 for(let d of [-1,1]){
 let v=13+d*((h.state==2?26:15)-abs(i-2)*3)
 poly(white,u,v,u+4,v-10*d,u+9,v)
 }
 }
 restore()
}
function atmosphere(){
 rect(0,0,1280,720,stage==1?'#4303694d':'#06033588')
 // Silhouettes of monumental sunken ribs.
 for(let i=-1;i<=1;i++){
 let v=((i+2)*530-cam*.28+1590)%1590-490
 save(640,v)
 for(let d of [-1,1]){
 save(0,0,d,1)
 g.beginPath();g.moveTo(420,420);g.bezierCurveTo(388,277,418,14,54,10)
 g.bezierCurveTo(335,84,290,258,268,436)
 fill('#04153350')
 restore()
 }
 restore()
 }
 if(stage==2){
 for(let i=0;i<64;i++){
 let u=640+sin(i*37+t*.21)*487,v=360+430*cos(i*77+t*.1)
 oval(u,v,1.6,'#ab9bff');glow(u,v,15,'#855eff66')
 }
 }
}
function percussion(i,root){
 if(i%8==0||stage&&i%16==11)tone(47,.23,.17,'sine',0,-27)
 if(i%8==4){
 tone(53,.13,.055,'triangle',0,-7)
 for(let j=0;j<6;j++)tone(85+j*2,.09,.009,'triangle',j*.003,-8)
 }
 if(i%4==2)tone(101,.055,.013,'square',0,-11)
 if(found.length&&i%4==0){
 let note=root+36+[7,2,0,2,5,7,12,7,0,7,12,14,12,7,5,2][i/4]
 tone(note,1,.065,'triangle')
 tone(note,.85,.027,'sine',.38)
 }
}

function guide(){
 rect(0,0,1280,720,'#010a20ee')
 label('PAUSED',640,114,64,white,'center','Arial Black,Arial')
 label('WASD / ARROWS   Swim      SPACE   Sonar      M   Sound',640,171,21,mint)
 let rows=[
 ['CALL','Ping inside the dotted ring. Bring every squid to the buoy.'],
 ['STUN','Ping pink jellies before contact. A sting costs 14 air.'],
 ['REFILL','Swim through a blue bubble for 24 air. Each works once.'],
 ['CHAIN','Pearls pay 200, 400, 600... until you take a hit.'],
 ['BONUS','Dock unharmed for 500. Each full unit of air pays 10.']
 ]
 rows.forEach(([a,b],i)=>{
 let y=246+i*60
 label(a,222,y,20,gold,'right');label(b,260,y,20,white,'left')
 })
 label(['Gold dots mark squidlings. Purple dots mark pearls.','Bright streams push sideways. Steer against the flow.','After a ping, swim out of the anglerâ€™s pink circle.'][stage],640,553,20,mint)
 badge('SPACE   /   RESUME',640,625,280,mint)
 label('R   Restart this dive',640,681,17,white)
}
function fossil(){
 save(0,0,.94)
 for(let i=0;i<38;i++){
 let a=i*.24,r=i*1.65
 line('#124057',1+i*.36,cos(a)*r,sin(a)*r,cos(a+.23)*(r+2),sin(a+.23)*(r+2))
 if(i%2==0)line('#236174',2,cos(a)*r,sin(a)*r,cos(a+.06)*r*1.16,sin(a+.06)*r*1.16)
 }
 restore()
}
function boat(){
 save(640,39+sin(clock*2)*4)
 poly(ink,-156,-25,176,-25,117,26,-99,26)
 poly('#e85e44',-131,8,138,8,117,26,-99,26)
 for(let i=-2;i<=2;i++)oval(i*39,-5,6,gold)
 for(let i of [-1,1]){
 glow(i*88,30,71,'#fff78c99')
 oval(i*88,28,12,white,4)
 }
 restore()
}
function ruins(){
 for(let i=0;i<7;i++){
 save(410+500*(i%2),380+i*340-cam*.82)
 g.rotate(.22*sin(i+1))
 for(let a=-2;a<3;a++)rect(a*17,-20,15,440,'#07345599')
 rect(-58,-42,131,32,'#062b4999')
 rect(-64,-56,143,12,'#0d4c61aa')
 for(let a=-2;a<=2;a++)oval(5+a*24,-25,6,'#09707b88')
 restore()
 }
}
// Dawn above the trench. The rescued school joins the last cadence.
function reunion(){
 let a=ending
 rect(0,0,1280,720,grad(0,720,'#241945','#ae4d79','#ff9568','#fcce74'))
 glow(640,338,376,'#ffd56acd')
 oval(640,400-min(130,a*55),125,'#ffec9e')
 seed=431
 for(let i=0;i<123;i++){
 let u=rand()*1280,v=rand()*284
 oval(u,v,rand()*2,'#fff3cd99')
 }
 for(let i=0;i<16;i++){
 let u=(rand()*1510+a*7)%1510-140
 oval(u,160+rand()*175,rand()*150,'#ffad8188',4+rand()*8)
 }
 for(let d of [-1,1]){
 save(640,351,d,1)
 poly('#653054',170,0,321,-49,367,-42,488,-89,577,-69,640,-142,640,12)
 poly('#37254b',272,0,419,-22,516,-62,594,-47,640,-69,640,8)
 restore()
 }
 rect(0,350,1280,370,grad(350,370,'#e07466','#603463','#0c1937','#020e20'))
 for(let i=0;i<210;i++){
 let v=rand()*346,u=640+(rand()-.5)*(187+v)+sin(a*3+i)*17
 oval(i%3?u:rand()*1280,350+v,rand()*79,'#ffdb9133',1+rand()*3)
 }
 for(let i=0;i<12;i++){
 let u=89+i*100+11*sin(i+a),v=352-85*max(0,sin(a*2.7-i*.59))
 squid(u,v,.87)
 oval(u,363,28,'#ffcf7266',3)
 }
 sub(640+min(350,a*70),394+sin(a*3)*6,1.3,1,.04*sin(a*3))
 label('ALL 12 HOME!',640,134,85,ink,'center','Arial Black,Arial')
 label('ALL 12 HOME!',640,127,85,white,'center','Arial Black,Arial')
 label('SCORE  '+score+'     /     BEST  '+best,640,519,27,white)
 label('LAST DIVE  +'+record+'    '+(perfect?'UNHURT +500':'') ,640,557,17,gold)
 badge('SPACE   /   PLAY AGAIN',640,615,287,mint)
 label('BELL DIVER     /     ASTRA  +  LATENT     /     16K',640,683,16,white)
}

// Low-pass water noise follows the propeller. A quieter high layer plays on ascent.
let sea,filter,nextBubble=0
function ocean(){
 let n=audio.sampleRate*3,buffer=audio.createBuffer(1,n,audio.sampleRate),data=buffer.getChannelData(0)
 for(let i=0;i<n;i++)data[i]=random()*2-1
 let source=audio.createBufferSource()
 source.buffer=buffer;source.loop=true
 filter=audio.createBiquadFilter();filter.type='lowpass'
 sea=audio.createGain();sea.gain.value=0
 source.connect(filter);filter.connect(sea);sea.connect(master);source.start()
}
function ambience(){
 if(!sea)return
 let speed=hypot(vx,vy)/320
 filter.frequency.value=188+speed*248+max(0,-vy)*.8+47*sin(t*4)
 sea.gain.value=.08+.2*speed
 if(audio.currentTime>nextBubble){
 nextBubble=audio.currentTime+.17+random()*.56
 if(speed>.2)tone(47+random()*17,.13,.021,'sine',0,12)
 }
}
function cadence(){
 for(let i=0;i<32;i++){
 let n=[50,46,53,48,50,46,48,50][i>>2]
 if(i%4==0)tone(n-12,1.8,.16,'triangle',i*.18)
 tone(n+[12,19,24,26][i%4],1,.09,'sine',i*.18)
 if(i%2==0)tone(62+[7,12,10,5,7,3,2,0,7,12,15,14,10,5,12,12][i/2],1.3,.063,'triangle',i*.18)
 }
}
function bubbles(){
 for(let i=0;i<25;i++){
 let v=(i*41+clock*48)%380,u=730-.32*v+sin(i+clock*2)*16
 oval(u,425-v,2+i%8,'#94ffff0d')
 stroke('#a2fffe66',1)
 oval(u-i%3,424-v-i%4,1.5,'#b1fdffaa')
 }
}
