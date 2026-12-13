#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;
const vec3 ink=vec3(.023,.017,.087),cream=vec3(1.3,1.,.51),red=vec3(1.,.072,.048),ice=vec3(.09,.92,.89);
float beat,bar,hit,scr,spin;
vec3 col,hot,cold;
float hash(float n){return fract(sin(n*43.1)*1831.13);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float box(vec2 p,vec2 r){p=abs(p)-r;return max(p.x,p.y);}
float line(vec2 p,vec2 a,vec2 b){
 vec2 v=b-a;return length(p-a-v*clamp(dot(p-a,v)/dot(v,v),0.,1.));}
void paint(float d,vec3 c){col=mix(col,c,1.-smoothstep(-.0015,.0015,d));}

// Windows are a sequencer. Three scales of setbacks, water tanks and aerials.
void street(vec2 p,float z){
 float id=floor(p.x),seed=hash(id+z);
 p.x=fract(p.x)-.5;
 p.y-=seed*1.6;
 vec3 wall=mix(ink,cold,z);
 float roof=max(abs(p.x)-.47,p.y);
 paint(min(roof,min(box(p,vec2(.31,.14)),box(p-vec2(.2,0),vec2(.018,.54)))),wall);
 paint(length(p-vec2(.2,.54))-.03,red*(1.+hit));
 vec2 w=p*vec2(8,7);
 float i=hash(floor(w.x)+id*11.+floor(w.y)*47.);
 if(roof<-.06&&i>.42)paint(box(fract(w)-.5,vec2(.27,.34)),mix(wall,i>.83?hot:cream,.16+.55*hash(i+floor(beat*.5))));
}

void record(vec2 p){
 float r=length(p),a=atan(p.y,p.x);
 paint(r-1.026,cream);
 paint(r-1.,ink+cold*(.07+.07*sin(310.*r)+.52*pow(abs(sin(a*2.+.35*sin(beat))),16.)));
 float k=a-spin;
 paint(max(abs(r-.936)-.019,sin(k*84.)),cream);
 paint(abs(r-.85)-.003,hot);
 paint(r-.4,hot);
 paint(max(r-.37,cos(k)),cream);
 paint(abs(r-.32)-.012,ink);
 paint(r-.105,ink);
 paint(r-.042,cream);
 // Catchlight travels with the record
 vec2 glint=abs(rot(-spin)*p-vec2(.855,0));
 col+=cream*.0014/(.001+glint.x*glint.y*27.+dot(glint,glint)*.14);
}

void face(vec2 p){
 float side=sign(p.x);
 p.x=abs(p.x);
 vec2 ear=rot(.29)*(p-vec2(.69,.74));
 float d=min(length(p*vec2(1,1.31))-1.,max(abs(ear.x)+ear.y*.57-.22,abs(ear.y)-.36));
 // headphones
 if(beat>=64.){
  paint(abs(length(p)-1.16)-.062,ink);
  paint(abs(length(p)-1.16)-.008,cream);
  vec2 h=rot(-.17)*(p-vec2(1.,.08));
  float f=box(h,vec2(.125,.24));
  paint(f-.105,ink);
  paint(f-.059,hot);
  paint(f-.036,ink);
  paint(box(h,vec2(.046,.18)),cold*hit);
 }
 paint(d-.019,cream);
 paint(d,ink);
 paint(max(abs(ear.x)+ear.y*.55-.114,abs(ear.y)-.175),hot);
 // whiskers
 for(float i=-1.;i<=1.;i++)
  paint(line(p,vec2(.56,-.21+i*.054),vec2(1.29,-.29+i*.23))-.009,cream);
 vec2 q=p-vec2(.39,.075);
 float blink=smoothstep(.04,.39,abs(mod(beat+2.,13.)-6.5))*smoothstep(38.,43.,beat)*(1.-smoothstep(250.,252.,beat));
 float eye=length(q)-.245;
 if(max(eye,abs(q.y-.09*q.x)-.008-.25*blink)<0.){
  col=mix(cream,hot,.6*smoothstep(.04,.25,q.y));
  q.x-=side*.112*sin(beat*.41+scr);
  q.y+=.045;
  paint(length(q*vec2(2.4-hit,1))-.217,ink);
  paint(length(q-vec2(.045,.115))-.041,cream);
  paint(length(q-vec2(-.024,.059))-.015,cream);
  if(beat>=224.&&beat<244.){
   q.x=abs(q.x+side*.112*sin(beat*.41+scr));
   q.y-=.03;
   paint(min(length(q-vec2(.068,.056))-.102,max(q.y-.01,q.x-.142-.78*q.y)),red);
  }
 }
 paint(max(p.x-p.y-.235,abs(p.y+.19)-.039),hot);
 if(mod(beat+2.,16.)<1.46||beat>251.)paint(length((p+vec2(0,.334))*vec2(1.34,1))-.109,red);
 paint(max(abs(length(p-vec2(.107,-.216))-.107)-.009,p.y+.218),cream);
}

void paw(vec2 p){
 float d=line(p,vec2(0),vec2(0,.41))-.203;
 for(float i=-1.;i<=1.;i++){
  vec2 q=p-vec2(i*.159,abs(i)*.068);
  d=min(d,length(q)-.136);
  paint(length((q+vec2(0,.122))*vec2(2,1))-.115,cream);
 }
 paint(d-.034,cream);
 paint(d-.024,ink);
 paint(d,ink);
 paint(box(p-vec2(0,.32),vec2(.21,.045)),hot);
 paint(box(p-vec2(0,.32),vec2(.21,.013)),ink);
 p.x=abs(p.x);
 paint(line(p,vec2(.08,-.09),vec2(.08,.013))-.009,hot);
}

// An avenue of paired towers, painted from back to front
void avenue(vec2 p){
 float t=spin*.89;
 p=rot(.21*sin(t*.23))*p;
 p.y+=.13+.14*sin(t*.36);
 float ground=max(.001,-p.y),z=1./ground;
 vec2 road=vec2(p.x*z,z+t);
 vec2 sky=p;
 if(p.y<0.)sky.y=-p.y+hash(floor(p.y*500.))*.033;
 vec2 center=vec2(.55*sin(t*.22),.4);
 paint(length(sky-center)-.324,cream);
 paint(max(abs(length(sky-center)-.4)-.016,sin(atan(sky.y-center.y,sky.x-center.x)*24.+spin)),cream);
 for(int i=14;i>=0;i--){
  float depth=float(i)+1.-fract(t),id=floor(t)+float(i);
  vec2 q=sky*depth;
  q.x-=1.06*sin(depth*.31+t*.22);
  float h=hash(id+sign(q.x));
  q.x=abs(q.x)-2.4-h;
  vec3 wall=mix(ink,cold,depth*.048);
  float d=box(q,vec2(.95,1.3+h*5.));
  paint(d-.036,hot);
  paint(d,wall);
  if(d<-.08){
   vec2 w=q*vec2(4,3);
   paint(box(fract(w)-.5,vec2(.36,.26)),mix(wall,cream,.74*hash(floor(w.x)*33.+id+floor(w.y))));
   paint(box(q-vec2(.69,2.),vec2(.057,3.)),hot);
  }
  if(mod(id,5.)<1.){
   paint(box(q+vec2(2.4+h,-1.7),vec2(3.2,.19)),ink);
   paint(box(q+vec2(2.4+h,-1.7),vec2(3.2,.032)),hot);
  }
 }
 if(p.y<0.){
  col*=vec3(.39,.47,.59);
  road.x-=1.06*sin(z*.31+t*.22);
  paint(abs(abs(road.x)-1.56)-.047,hot);
  paint(max(abs(abs(road.x)-.55)-.036,sin(road.y*4.)),cream);
 }
}
// Silhouettes with wagging tails on the wires and in the front row
void kitten(vec2 p,float seed,vec3 fur){
 float t=beat*3.14159+seed*3.;
 for(int i=0;i<6;i++){
  float f=float(i)*.16;
  vec2 q=vec2(.24+.27*sin(t+f*3.),f);
  paint(line(p,q,vec2(.24+.27*sin(t+(f+.16)*3.),f+.16))-.041,fur);
 }
 p.y+=.04;
 paint(length(p*vec2(1,.58)-vec2(0,.27))-.31,fur);
 p-=vec2(.073*sin(t),.95+.07*cos(t));
 p.x=abs(p.x);
 paint(min(length(p*vec2(1,1.3))-.42,max(abs(p.x-.287)+.41*p.y-.205,abs(p.y-.24)-.21)),fur);
}
void main(){
 beat=R.z*8./3.;
 bar=mod(beat,32.);
 hit=exp(-5.*fract(beat));
 float u=max(mod(beat,8.)-6.,0.);
 scr=beat>=64.?sin(u*6.283)*.73:0.;
 spin=beat*1.31+scr;
 bool train=beat>=128.&&beat<160.,duo=beat>=160.&&beat<192.,top=beat>=192.&&beat<224.;
 float night=beat<64.?smoothstep(16.,48.,beat):train||duo?1.:0.;
 hot=mix(red,ice,night);
 cold=mix(vec3(.29,.094,.36),vec3(.17,.24,.62),night);
 vec2 uv=(gl_FragCoord.xy*2.-R.xy)/R.y;
 vec2 p=uv*(1.-.033*hit);
 if(beat>=96.&&beat<128.&&bar>=16.)p=p*(.73+.08*cos(bar*.79))+vec2(.33*sin(beat*.42),-.39);
 if(duo&&bar>=16.)p*=1.+.22*smoothstep(16.,30.,bar);
 if(beat>=64.)p=rot(.055*sin(beat*.74)+scr*.12)*p;
 if(beat>=224.)p*=1.32-.33*smoothstep(0.,19.,bar);
 if(beat>=64.&&beat<80.){
  float zoom=smoothstep(8.,16.,bar);
  vec2 aim=rot(-.125*sin(beat*1.57))*vec2(.39+.112*sin(beat*.41+scr),.03)+vec2(.15*sin(beat*.39),-.054+.042*cos(beat*3.14159));
  p=p*(.51-.45*zoom)+mix(vec2(.19,.035),aim,zoom);
 }
 col=mix(mix(cream,red,.32),mix(red,cold,night),clamp(.6+p.y*.55,0.,1.));
 vec2 moon=p-vec2(.86-.011*min(beat,52.),.32);
 float a=atan(moon.y,moon.x);
 col+=cream*(.07*step(.4,sin(a*34.+beat*.6))+.17*hit);
 paint(length(moon)-.49,cream*1.15);
 if(beat>15.&&beat<40.)record(moon/(.49*smoothstep(15.,18.,beat)));
 // little holes in the cloud cover
 for(float i=0.;i<3.;i++){
  vec2 cloud=p+vec2(.23*spin+2.6*i,.22-.44*i);
  cloud.x=mod(cloud.x,5.)-2.5;
  float shape=length(cloud*vec2(.16,2.4));
  paint(max(shape-.16,abs(fract(cloud.y*65.)-.5)-.28),cream);
 }
 for(float i=0.;i<3.;i++){
  vec2 q=p*(4.-i*.94)+vec2(spin*(train?1.7:.17)*(i+1.),3.6-i*.86);
  street(q,.86-i*.31);
 }
 if(beat>=224.){
  col=mix(col,cold,.56);
  vec2 light=vec2(abs(p.x)-1.44,p.y+.83);
  float angle=atan(light.x,light.y);
  for(float j=-1.;j<=1.;j++){
   float ray=abs(angle+.53+.6*sin(beat*.42)+j*.16);
   col+=mix(ice,cream,hit)*(.42*exp(-48.*ray)+.16*exp(-9.*ray));
  }
  col+=hot*exp(-3.*length(light));
  vec2 stack=vec2(abs(p.x)-1.48,p.y+.51);
  paint(box(stack,vec2(.274,.78)),ink);
  for(float i=-1.;i<=1.;i++){
   float cone=length(stack-vec2(0,i*.51));
   paint(cone-.24,cold);
   paint(cone-.226,ink);
   paint(cone-.18-.037*hit,cold*.52);
   paint(cone-.15-.037*hit,ink);
   paint(cone-.068-.03*hit,hot);
  }
 }
 if(beat>=24.&&!top){
  float y=beat<64.?mix(-1.91,-.054,smoothstep(24.,51.,beat)):train?-.13:.142;
  vec2 head=p-vec2(.15*sin(beat*.39),y+.042*cos(beat*3.14159));
  // Track jacket and zip
  vec2 jacket=vec2(abs(p.x),p.y-y);
  float jd=line(jacket,vec2(0,-.8),vec2(.69,-.88))-.57;
  paint(jd-.022,cream);
  paint(jd,ink);
  paint(jd+.054,cold*.51);
  paint(jd+.16,ink);
  paint(max(jd+.2,jacket.x-.028),cream);
  paint(length(jacket-vec2(0,-.67))-.076,hot);
  face(rot(.125*sin(beat*1.57))*head/(beat<96.?1.:.73));
 }
 if(beat>=96.&&!train){
  vec2 q=p;
  if(duo)q.x=abs(q.x)-.94;
  q.y+=.96;
  q/=duo?.67:.78;
  if(top){
   q=rot(.22*beat)*p*(1.12+.43*cos(bar*.4));
   col=hot*(.7+.23*step(.5,fract(q.y*13.)));
   vec2 panel=vec2(abs(q.x)-1.48,q.y);
   paint(box(panel,vec2(.26,1.14))-.07,ink);
   for(float j=-1.;j<=1.;j++){
    vec2 v=panel-vec2(j*.157,.47);
    paint(box(v,vec2(.053,.62)),cold*.36);
    if(v.y<.46*cos(beat*3.14+j)+hit*.19)
     paint(box(vec2(v.x,mod(v.y,.078)-.039),vec2(.041,.024)),v.y>.26?red:ice);
    v.y+=.86;
    paint(length(v)-.071,cream);
    paint(length(v)-.055,ink);
    paint(line(v,vec2(0),.058*vec2(cos(j+beat),sin(j+beat)))-.012,cream);
    for(float k=0.;k<3.;k++){
     v.y+=.192;
     paint(box(v,vec2(.063,.074)),mod(floor(beat*4.)+3.*j+k,9.)<1.?cream:hot*.62);
    }
   }
   paint(box(q,vec2(1.14))-.07,ink);
  }
  if(!top)q.y*=1.24;
  record(q);
  vec2 hand=q-vec2(duo?-.29:.59+.12*sin(beat*1.57),.53);
  if(duo)hand.x=-hand.x;
  if(duo&&p.x<0.)hand.y+=.2*cos(beat*3.14);
  if(top)hand.x+=1.22;
  if(abs(scr)>.06){
   vec2 v=hand-vec2(-.28,.25)*scr;
   float f=floor(atan(v.y,v.x)*3.82);
   float star=fract(atan(v.y,v.x)*3.82)-.5;
   paint(max(abs(star)-.09,abs(length(v)-.43)-.32*hash(f)*abs(scr)),cream);
  }
  paw(rot(top?0.:1.19+scr*.44)*(hand-vec2(-.28,.25)*scr));
  if(top){
   vec2 v=q-vec2(.91,.91);
   float arm=line(v,vec2(0),vec2(-.41,-.69));
   paint(arm-.045,ink);
   paint(arm-.022,cream);
   paint(length(v)-.103,cream);
   paint(length(v)-.068,ink);
   paint(box(rot(.55)*(v+vec2(.41,.69)),vec2(.068,.123)),hot);
  }
  if(!duo&&!top){
   q.x=-q.x;
   paw(rot(.84)*(q-vec2(.96,.41+.14*hit)));
  }
 }
 if(train){
  vec2 q=p+vec2(spin*1.6,.59);
  q.x=mod(q.x,2.8)-1.4;
  paint(box(q,vec2(1.38,.38))-.033,ink);
  paint(abs(q.y+.194)-.048,hot);
  if(abs(q.x)<1.32)paint(box(vec2(mod(q.x,.44)-.22,q.y-.089),vec2(.165,.102))-.019,cream);
  paint(p.y+.93,ink);
  paint(abs(q.y-.265)-.009,cold);
  paint(box(q-vec2(0,-.046),vec2(.015,.31)),hot);
  if(abs(q.x)<1.32){
   vec2 glass=vec2(mod(q.x,.44)-.22,q.y-.089);
   paint(box(glass,vec2(.157,.095)),mix(hot,cream,.6));
   float person=line(glass,vec2(.04,-.013),vec2(.04,-.05));
   paint(person-.052,ink);
   paint(length(glass-vec2(.04,-.119))-.093,ink);
  }
 }
 if(beat<40.||train){
  vec2 q=p+vec2(spin*(train?1.1:.28),0);
  q.x=mod(q.x,4.)-2.;
  for(float i=0.;i<3.;i++)
   paint(abs(q.y-.72-.065*i+.091*q.x*q.x)-.007,ink);
  if(beat<32.)kitten((q-vec2(.6,.687))/.168,1.,ink);
  q.x=abs(q.x)-2.;
  paint(min(abs(q.x)-.035,box(q-vec2(0,.56),vec2(.28,.036))),ink);
 }
 if((beat>=80.&&beat<96.)||(beat>=144.&&beat<160.)){
  col=mix(red,cold,night)*(.72+p.y*.27)+cream*exp(-abs(p.y)*4.);
  avenue(p*(1.+.21*sin(bar)));
 }
 if(beat>=224.){
  float t=beat-224.;
  vec2 rain=uv*vec2(7.,4.);
  float id=floor(rain.x);
  rain.y+=t*(.33+.31*hash(id));
  float n=hash(id*71.+floor(rain.y));
  rain=fract(rain)-.5+.34*vec2(sin(t+n*62.),n);
  paint(box(rot(n*120.+t*3.)*rain,vec2(.032,.077)*min(1.,t)),n>.65?ice:n>.33?cream:hot);
  for(int i=0;i<2;i++){
   vec2 q=uv*vec2(3.9,3.55)+vec2(float(i)*.61,3.78-.32*float(i)+1.4*exp(-.47*t));
   float seed=hash(floor(q.x));
   q.y+=seed*.31+.24*cos(beat*3.14+seed*2.);
   q.x=fract(q.x)-.5;
   kitten(q,seed,i==0?cold*.54:ink);
  }
 }
 O=vec4(col,1);
}
