#version 300 es
precision highp float;
out vec4 O;
uniform vec4 R;
vec3 riff(float beat){
  int bar=int(beat/4.);
  float t=mod(beat+(bar>=4&&bar<20?16.:0.),32.);
  int k=int(t);
  int j=k*2;
  bool late=fract(t)>=.64;
  int melody[64]=int[64](
    7,10,12,-2,-1,7,10,12, 14,-2,11,7,5,-2,-1,2,
    3,7,12,15,14,12,10,7, 4,-2,0,-1,-1,4,7,10,
    8,-2,12,-2,15,12,8,7, 6,-2,8,12,18,-2,12,-1,
    17,15,14,12,11,14,17,14, 12,-2,-1,7,11,10,8,7);
  int solo[32]=int[32](
    19,-2,17,15,17,15,12,-1, 14,17,20,19,17,-2,14,11,
    12,7,10,12,15,-2,-1,12, 16,19,22,19,16,12,10,7);
  if(bar>=24&&bar<32&&k<16)
    for(int i=0;i<32;i++)melody[i]=solo[i];
  int a=melody[j],c=melody[j+1];
  float age=fract(t),dur=c==-2?.96:.61;
  if(late&&c!=-2){a=c;age-=.64;dur=.35;}
  if(bar<4||bar>=20&&bar<24||bar>=44){
    a=int[8](0,3,7,6,5,7,10,11)[k%8];
    age=fract(t);
    dur=bar<4?.32:.56;
    if(bar<4&&k<8||bar>=20&&bar<24&&k%4!=0||bar>=44&&k>16)a=-1;
    if(bar>=44){
      a=int[16](12,15,12,7,12,-1,-1,-1,-1,-1,-1,-1,0,12,-1,-1)[k-16];
      dur=k==20?.99:.45;
    }
  }
  return vec3(float(a),age,dur);
}
const vec3 ink=vec3(.081,.036,.087),ivory=vec3(1.,.92,.68),gold=vec3(1.,.63,.085),red=vec3(.99,.158,.074),rust=vec3(.62,.162,.024);
vec3 color;
float aa,beat,pulse,swing,note,glide,moving;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float oval(vec2 p,float x,float y){return (length(p/vec2(x,y))-1.)*min(x,y);}
float seg(vec2 p,vec2 a,vec2 b){vec2 v=b-a;return length(p-a-v*clamp(dot(p-a,v)/dot(v,v),0.,1.));}
void fill(float d,vec3 c){color=mix(color,c,1.-smoothstep(-aa,aa,d));}
void draw(float d,vec3 c){fill(d-.024,ink);fill(d,c);}
void bone(vec2 p,vec2 a,vec2 b){
 draw(min(seg(p,a,b)-.038,min(length(p-a),length(p-b))-.067),ivory);
}
void man(vec2 q,float id){
 float s=sin(beat*3.14159+id),rise=max(0.,-pulse),tap=beat>=80.&&beat<96.?1.:0.;
 vec2 hip=vec2(.16*s,1.09+.104*pulse);
 vec2 neck=hip+vec2(.18*s,.82+.03*swing);
 vec2 skull=neck+vec2(.09*s,.77+.064*pulse);
 bool wink=beat>=184.;
 if(wink)skull=vec2(0.,2.8+.021*pulse);
 float lean=.13*s+.18*note-.075;
 vec2 lip=skull+rot(lean)*vec2(.415,-.45);
 float aim=lean+.28*sin(.79*beat+id)+.26*glide;
 if(beat<16.||beat>=176.)aim=.085*swing-.19-.57*smoothstep(180.,181.,beat);
 // soft shadow, two stepping feet
 fill(oval(q,.94,.096),ink);
 for(float i=-1.;i<2.;i+=2.){
  float up=max(0.,i*s);
  vec2 foot=vec2(i*.43+(.3+.32*tap)*up,.137+(.2+.46*tap)*up);
  vec2 knee=mix(foot,hip,.53)+vec2(.19+.2*up-.105*pulse,.03);
  bone(q,hip+vec2(.1*i,0.),knee);
  bone(q,knee,foot);
  vec2 z=rot(.36*up)*(q-foot);
  draw(min(oval(z-vec2(.11,0),.315,.115),oval(z+vec2(.05,-.04),.156,.136)),ink);
  fill(oval(z-vec2(.07,0),.09,.102),ivory);
  fill(oval(z-vec2(.23,.05),.068,.016),ivory);
  fill(oval(z-vec2(.1,-.101),.31,.014),gold);
 }
 bone(q,hip,skull-vec2(0,.35));
 vec2 z=q-hip;
 z.x=abs(z.x);
 draw(oval(z-vec2(.127,.00),.173,.16),ivory);
 fill(oval(z-vec2(.16,.02),.069,.085),ink);
 for(float i=0.;i<4.;i++){
  z=q-mix(hip,neck,.38+.15*i);
  z.y-=.53*z.x*z.x;
  draw(abs(oval(z,.25+.035*i,.095))-.027,ivory);
 }
 vec2 tie=q-neck;
 tie.x=abs(tie.x);
 draw(oval(rot(.14)*(tie-vec2(.169,.038)),.148,.142),red);
 draw(length(tie-vec2(.04,.04))-.085,gold);
 // At the drum break, he palms his own head from hand to hand.
 if(tap>0.){
   float phase=mod(beat,2.);
   for(float h=-1.;h<2.;h+=2.){
     vec2 elbow=neck+vec2(h*.52,-.41);
     vec2 hand=neck+vec2(h*1.04,.21+.18*h*cos(3.14159*beat));
     bone(q,neck,elbow);
     bone(q,elbow,hand);
     for(float j=-1.;j<2.;j++)draw(oval(q-hand-vec2(.093*j,.056*j*j),.069,.102),ivory);
   }
   skull=vec2(hip.x+cos(3.14159*phase)*1.14,2.88+1.04*abs(swing));
   lean=beat*3.14159;
 }
 // cranium, grin and eyes
 z=rot(-lean)*(q-skull);
 float jaw=.06*(1.-note)+tap*(.044+.044*pulse);
 draw(oval(z-vec2(.201,-.49-jaw),.246,.112),ivory);
 fill(oval(z-vec2(.204,-.49-jaw),.179,.053),ink);
 float head=min(oval(z,.554,.508),oval(z-vec2(.15,-.31),.35,.181));
 draw(head,ivory);
 fill(max(head,-oval(z-vec2(.11,.061),.54,.48)),vec3(.85,.51,.22));
 for(float i=0.;i<4.;i++)draw(oval(z-vec2(.102+i*.09,-.39),.044,.078),ivory);
 fill(oval(z-vec2(.279,-.234),.05,.065),ink);
 for(float i=0.;i<2.;i++){
   vec2 eye=z-vec2(i*.396-.001,-.034);
   eye.y+=.04*eye.x;
   float w=.189-.071*i;
   if(wink&&beat>188.66&&beat<189.54&&i==0.){
     eye.y+=.49*abs(eye.x);
     fill(oval(eye,w,.019),ink);
     continue;
   }
   fill(oval(eye,w,.183),ink);
   fill(oval(eye-vec2(w*.33,.039*s),.051,.032+.055*note+.024*tap),ivory);
 }
 // fedora
 z=rot(.19+.067*s)*(z-vec2(0,.334+.11*rise+.25*tap));
 draw(max(abs(z.x)-.36-.16*z.y,abs(z.y-.18)-.15)-.078,ink);
 fill(max(abs(z.x)-.445,abs(z.y-.094)-.064),red);
 draw(oval(z,.715,.068),ink);
 fill(oval(z-vec2(0.,.04),.657,.011),gold);
 fill(oval(rot(-.05)*(z-vec2(0,.407)),.37,.022),gold);
 if(tap>0.||wink)return;
 // brass and articulated arms
 z=rot(-aim)*(q-lip);
 float slide=1.44+.83*(1.-glide);
 for(float i=0.;i<2.;i++){
   vec2 hand=vec2(mix(.266,slide-.525,i),-.23);
   vec2 elbow=mix(neck-lip,rot(aim)*hand,.53)+vec2(-.19,-.46-.18*i);
   bone(q,neck+vec2(.26-.5*i,0),lip+elbow);
   bone(q,lip+elbow,lip+rot(aim)*hand);
   draw(seg(z,hand-vec2(0,.163),hand+vec2(0,.24))-.023,gold);
 }
 float tube=abs(length(vec2(z.x-clamp(z.x,0.,slide),abs(z.y+.17)))-.17);
 tube=max(tube,-z.x);
 tube=min(tube,max(z.x,abs(length(vec2(min(z.x+.29,0.),z.y+.475))-.135)));
 
 draw(tube-.035,gold);
 fill(tube-.011,ivory);
 draw(oval(z,.074,.1),gold);
 vec2 bell=z-vec2(1.29,-.61);
 float radius=.052+.335*exp(5.*min(0.,bell.x));
 draw(max(max(abs(bell.y)-radius,bell.x),-z.x),gold);
 fill(max(max(abs(bell.y+.49*radius)-.32*radius,bell.x),-z.x),rust);
 fill(max(max(abs(bell.y-.44*radius)-.17*radius,bell.x),-z.x),ivory);
 draw(oval(bell,.117,.399),gold);
 fill(oval(bell-vec2(.018,0),.072,.343),rust);
 fill(oval(bell-vec2(.038,0),.043,.238),ink);
 // flying eighth notes, with the printed accent marks
 for(float i=0.;i<3.;i++){
   vec2 mark=rot(.61-i*.22)*(bell-vec2(.33+.43*i+.71*moving,.22+.22*i+.13*sin(beat*6.28+i)));
   if(note>.1&&i<2.+pulse){
     draw(oval(mark,.097,.063),ivory);
     draw(min(seg(mark,vec2(.07,0),vec2(.07,.31)),seg(mark,vec2(.07,.31),vec2(.19,.19)))-.022,ivory);
   }
 }
 for(float i=0.;i<2.;i++){
   vec2 hand=vec2(mix(.266,slide-.525,i),-.221);
   for(float h=-1.;h<2.;h++)draw(oval(z-hand-vec2(.019*h,.066*h),.107,.035),ivory);
 }
}
void main(){
 vec2 uv=(gl_FragCoord.xy-.5*R.xy)/R.y;
 beat=floor(R.z*30.)*.08;
 pulse=-cos(beat*6.283185);
 swing=sin(beat*3.14159);
 vec3 m=riff(beat);
 moving=m.y/m.z;
 note=step(0.,m.x)*(1.-smoothstep(.75*m.z,m.z,m.y));
 glide=clamp(mix(riff(beat-.15).x,m.x,smoothstep(0.,.15,m.y))/21.,0.,1.);
 int bar=int(beat/4.);
 float f=fract(beat/16.);
 vec2 p=uv;
 float scale=4.37;
 vec2 center=vec2(.59,1.79);
 bool chorus=bar>=12&&bar<20||bar>=32&&bar<44;
 if(bar<4){scale=4.6-.41*f;center=vec2(2.09,1.77);}
 if(bar>=8&&bar<12||bar>=24&&bar<28||bar>=44){scale=2.15+.34*f;center=vec2(.83,2.44);p=rot(.09*swing)*p;}
 if(bar>=20&&bar<24){scale=bar==21?1.56:5.76;center=bar==21?vec2(.3,.58):vec2(.18,2.32);if(bar==22){scale=3.12;center=vec2(.06,3.16);}}
 bool wheel=bar>=36&&bar<40;
 if(chorus){
   scale=5.74+.25*sin(beat*.4);
   p=rot(.076*sin(.39*beat))*p;
   if(bar>=16&&bar<20||bar>=40){
     center.x+=1.29*sin(beat*.39);
     scale=bar<20?3.6+f:6.16-1.11*f;p=rot(.13*swing)*p;
   }
 }
 if(wheel){center=vec2(0);scale=11.8-2.1*f;p=rot(beat*.31)*p;}
 if(bar>=28&&bar<32){
   scale=4.33-.56*f;
   p.x=abs(p.x)-.45;
   p=rot(.073*swing)*p;
 }
 
 if(bar>=44){scale=4.64;center=vec2(2.07,1.8);}
 if(bar>=46){scale=2.09-.55*f;center=vec2(.01,2.84);}
 
 
 aa=scale/R.y*.82;
 p=p*scale+center;
 vec2 v=wheel?p:p-vec2(.15,2.);
 float angle=atan(v.y,v.x);float rays=sin(24.*angle+beat);
 vec3 bg=bar>=20&&bar<32?vec3(.027,.43,.424):bar>=32&&bar<44?vec3(.78,.048,.29):red;
 if(wheel)bg=vec3(.39,.038,.49);
 if(bar>=28&&bar<32)bg=uv.x<0.?vec3(.04,.34,.51):vec3(.93,.223,.023);
 color=mix(ink,bg,.59+.14*sign(rays)+.047*pulse);
 // marquee of chasing lights
 
 float r=length(v);
 fill(r-1.96,ink);
 fill(r-1.91,gold);
 fill(r-1.87,bg*.63);
 fill(r-1.72,gold);
 fill(r-1.69,bg*.94);
 fill(r-1.48,mix(gold,ivory,.62+.35*v.y));
 float arc=mod(angle+.06545,.1309)-.06545;
 float bulbs=length(vec2(arc*1.8,r-1.793));
 float light=sin(4.0*angle+floor(beat*2.)*1.57);
 fill(bulbs-.055,light>-.17?ivory:gold);
 if(!wheel&&p.y<.0){
   vec2 floorUV=vec2(p.x*3.,6.)/(1.-p.y);
   color=mix(ink,bg,.26*mod(floor(floorUV.x)+floor(floorUV.y),2.));
 }
 // Marquee, drifting stars and spotlight beams
 if(!wheel){
   float spot=abs(abs(v.x)-2.5+.48*v.y+.64*sin(beat*.71));
   color+=vec3(.21,.17,.071)*(1.-smoothstep(.77,1.14,spot+.24*v.y));
 }
 vec2 star=p+.18*vec2(sin(beat*.84),beat);
 float seed=fract(sin(dot(floor(star),vec2(8.7,2.19)))*743.);
 vec2 spark=sqrt(abs(fract(star)-vec2(.18,.74)*seed-.11));
 if(r>2.&&seed>.48)fill(spark.x+spark.y-.34-.11*sin(seed*62.+beat*4.),ivory);
 
 if(wheel){
   // A spangled rotating mirror ball fills the hub.
   if(r<1.46){
     vec3 ball=vec3(p/1.46,sqrt(max(0.,1.-r*r/2.1316)));
     vec2 facet=vec2(atan(ball.x,ball.z)+beat*.37,asin(ball.y))*8.;
     vec2 n=floor(facet);
     float twinkle=fract(sin(dot(n,vec2(1.3,91.)))*61.99);
     float sun=length(ball.xy-vec2(-.33,.36));
     color=mix(bg*.41,gold,twinkle*ball.z);
     color+=vec3(.99,.88,.57)*smoothstep(.75,.99,twinkle+.24*sin(beat*4.+n.x));
     color*=step(.061,min(fract(facet.x),fract(facet.y)));
     color+=.96*exp(-5.*sun);
   }
   for(float h=0.;h<6.;h++){
     vec2 pos=rot(h*1.04719755)*p-vec2(-.47,1.57);
     if(abs(pos.x-1.35)<3.05&&abs(pos.y-2.1)<2.45)man(pos,.32*sin(h*2.094));
   }
 }else if(chorus){
   for(float i=-1.;i<2.;i++){
     vec2 q=p-vec2(i*3.18,abs(i)*.27);
     if((bar>=16&&bar<20||bar>=40)&&i==1.)q.x=1.18-q.x;
     man(q,i*.35);
   }
 }else man(p,0.);
 // The front row starts dancing in the last reprise.
 if(bar>=40&&bar<44){
   vec2 head=uv*7.;
   float n=floor(head.x+.5);
   head.x-=n+.076*sin(beat*3.14159+n);
   head.y+=3.39+.114*sin(beat*6.283+n);
   draw(length(head)-.385,ink);
   head=rot(.13*sin(beat*2.+n))*head;
   fill(oval(head-vec2(0.,.31),.48,.045),ink);
   fill(max(abs(head.x)-.259,abs(head.y-.45)-.125),ink);
   fill(max(abs(head.x)-.262,abs(head.y-.377)-.02),red*.63);
 }
 
 O=vec4(color,1.);
}
