#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;
float T,        // time
 A,             // 0: the figures as they stand, else the clock of their shadows
 H;             // nearest distance
int M;          // material: 1 gold 2 bronze 3 wood 4 hair 5 shelf 6 wall 7 lamp 8 dark wood
bool Q;         // lamps are left out for shadow rays
int W;          // solo: 1 rider, 2 bird, 3 budai, 0 everybody
vec3 L[2],E;    // lights and their strength
float hash(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float noise(vec3 p){
 vec3 i=floor(p),f=p-i;f*=f*(3.-2.*f);vec2 e=vec2(0,1);
 return mix(mix(mix(hash(i),hash(i+e.yxx),f.x),mix(hash(i+e.xyx),hash(i+e.yyx),f.x),f.y),
  mix(mix(hash(i+e.xxy),hash(i+e.yxy),f.x),mix(hash(i+e.xyy),hash(i+1.),f.x),f.y),f.z);
}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float sm(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float ell(vec3 p,vec3 r){float k=length(p/r);return k*(k-1.)/length(p/r/r);}
float cap(vec3 p,vec3 a,vec3 b,float r,float s){
 p-=a;b-=a;float h=clamp(dot(p,b)/dot(b,b),0.,1.);return length(p-b*h)-mix(r,s,h);
}
float disc(vec3 p,float r,float h){return max(length(p.xz)-r,abs(p.y)-h)-.02;}
void add(float d,int m){if(d<H){H=d;M=m;}}

void buddha(vec3 p){
 float b=length(p-vec3(0,1.6,0))-2.1;if(b>.3){add(b,1);return;}
 vec3 q=vec3(abs(p.x),p.yz),v=p*vec3(1,1,1.12);
 float d,r=length(v.xz),a=mod(atan(v.x,v.z),.3491)-.1745;
 // lotus throne
 d=min(disc(v-vec3(0,.07,0),1.2,.06),disc(v-vec3(0,.57,0),1.1,.03));
 add(sm(d,disc(v-vec3(0,.3,0),.95,.2),.1),2);
 add(ell(vec3(a*r,p.y-.32,r-1.07),vec3(.2,.21,.12)),2);
 add(ell(vec3(a*r,p.y-.31,r-1.15),vec3(.11,.13,.08)),1);
 // body
 d=ell(q-vec3(.5,.8,-.1),vec3(.66,.22,.5));
 d=sm(d,cap(q,vec3(.95,.8,-.15),vec3(0,.83,-.55),.19,.14),.12);
 d=sm(d,ell(p-vec3(0,1.4,.12),vec3(.45,.75,.33)),.15);
 d=sm(d,ell(p-vec3(0,1.82,.08),vec3(.55,.34,.34)),.15);
 d=sm(d,cap(q,vec3(0,2.02,.1),vec3(.55,1.94,.1),.17,.17),.12);
 d=sm(d,cap(q,vec3(.62,1.9,.1),vec3(.8,1.3,.03),.16,.13),.08);
 d=sm(d,cap(q,vec3(.8,1.3,.03),vec3(.17,1.02,-.5),.13,.08),.06);
 // folds of the robe
 r=smoothstep(-.02,.02,p.x*.75+p.y-1.93+.2*step(.62,q.x)*p.x);
 b=smoothstep(2.12,2.05,p.y)*(p.x<0.&&p.y>1.0?r:1.)*step(.58,p.y);
 b=p.y>1.02&&p.x<.55*(1.95-p.y)-.12?0.:1.;
 d-=b*(.012+.012*sin(p.y*34.+p.x*22.+9.*p.z*p.x));
 add(d,b>.5&&p.y<2.1?2:1);
 d=ell(p-vec3(0,1.02,-.52),vec3(.27,.07,.17));
 // head
 d=min(d,cap(p,vec3(0,2.,.05),vec3(0,2.4,.02),.18,.16));
 float h=ell(p-vec3(0,2.62,0),vec3(.29,.375,.31));
 h=sm(h,cap(p,vec3(0,2.7,-.3),vec3(0,2.555,-.345),.018,.036),.05);
 h=sm(h,cap(q,vec3(.035,2.72,-.285),vec3(.17,2.72,-.235),.02,.012),.05);
 h=sm(h,ell(q-vec3(.115,2.645,-.248),vec3(.075,.036,.04)),.02);
 h=sm(h,ell(p-vec3(0,2.468+q.x*q.x*2.,-.3),vec3(.09,.014,.03)),.012);
 h=sm(h,ell(p-vec3(0,2.442+q.x*q.x*2.,-.292),vec3(.065,.015,.034)),.012);
 h=sm(h,ell(p-vec3(0,2.34,-.23),vec3(.1,.06,.07)),.08);
 h=min(h,cap(q,vec3(.3,2.74,.04),vec3(.315,2.38,.03),.045,.05));
 add(sm(d,h,.05),1);
 d=sm(ell(p-vec3(0,2.77,.05),vec3(.325,.28,.335)),ell(p-vec3(0,3.04,.07),vec3(.17,.18,.17)),.06);
 d=max(d,2.56-p.z*.9-p.y);
 a=atan(p.x,p.z-.05);
 add(d-.022*abs(sin(a*11.)*sin(p.y*42.)),4);
 add(length(p-vec3(0,3.25,.07))-.05,1);
}
void rider(vec3 p){
 float b=length(p-vec3(0,1.5,0))-1.9;if(b>.3){add(b,3);return;}
 // carved stand
 vec3 v=p*vec3(1,1,1.7);
 float d=disc(v-vec3(0,.3,0),.95,.03),a=atan(v.x,v.z)*7.,s=A*9.4248,g=A>0.?1.:0.;
 v.y=(p.y-.15)*14.;
 d=min(d,max(disc(p*vec3(1,1,1.7)-vec3(0,.14,0),.9,.12),.02-.05*max(abs(sin(a))-.35,min(abs(v.y)-1.1,abs(fract(a/6.2832)-.5)*3.-.2))));
 d=min(d,ell(p-vec3(0,.36,0),vec3(.85,.16,.42))-.015*noise(p*9.));
 add(d*.8,3);
 p.y-=.38+g*(.12+.1*sin(s));
 p.xy=mix(p.xy,(p.xy-vec2(0,1.2))*rot(.12*sin(s+1.))+vec2(0,1.2),g);
 // horse
 d=cap(p,vec3(-.42,1.2,0),vec3(.45,1.22,0),.26,.29);
 d=sm(d,cap(p,vec3(-.5,1.3,0),vec3(-.83,1.88,0),.21,.12),.14);
 d=sm(d,cap(p,vec3(-.83,1.92,0),vec3(-1.12,1.64,0),.115,.065),.05);
 d=sm(d,cap(vec3(p.xy,abs(p.z)),vec3(-.78,1.98,.05),vec3(-.76,2.13,.07),.04,.01),.03);
 d=sm(d,max(cap(p,vec3(-.3,1.45,0),vec3(-.7,2.02,0),.17,.1),abs(p.z)-.045)-.015*sin(p.y*38.+p.x*25.),.05);
 d=sm(d,cap(p,vec3(.7,1.38,0),vec3(.98,1.1-.05*g*sin(s),0),.07,.12),.05);
 d=sm(d,cap(p,vec3(.98,1.1,0),vec3(1.+.3*g,.55+.4*g,0),.12,.03)-.012*sin(p.x*70.),.08);
 for(int i=0;i<4;i++){
  float x=i<2?-.45:.5,z=float(i%2)*.3-.15,
   u=mix(i==0?-.75:i==1?.05:i==2?.35:-.12,.85*sin(s+float(i)*.7+(i<2?0.:2.2)),g),
   w=u+mix(i==0?1.5:i<2?.05:-.5,(i<2?1.:-1.)*(.6+.6*cos(s+float(i)*.7)),g);
  vec3 h=vec3(x,1.12,z),k=h+.48*vec3(sin(u),-cos(u),0),f=k+.5*vec3(sin(w),-cos(w),0);
  d=sm(d,cap(p,h,k,i<2?.13:.17,.065),.07);
  d=sm(d,cap(p,k,f,.06,.045),.03);
  d=min(d,cap(p,f,f+vec3(-.03,-.05,0),.055,.07));
 }
 // rider
 v=vec3(p.xy,abs(p.z));
 float n=.012*sin(p.y*30.+p.x*40.+sin(p.x*17.)*2.);
 d=min(d,sm(cap(p,vec3(.03,1.5,0),vec3(-.04,1.98,0),.21,.2)-n,ell(v-vec3(.05,1.42,.14),vec3(.3,.22,.24))-n,.12));
 d=sm(d,cap(v,vec3(-.02,1.42,.24),vec3(-.24,1.12,.33),.13,.1)-n,.05);
 d=min(d,cap(v,vec3(-.24,1.12,.33),vec3(-.12,.8,.34),.09,.07));
 d=min(d,cap(v,vec3(-.12,.76,.34),vec3(-.27,.74,.34),.055,.04));
 d=min(d,sm(length(p-vec3(-.07,2.3,0))-.125,cap(p,vec3(-.03,2.42,0),vec3(.03,2.54,0),.07,.03),.05));
 d=sm(d,cap(p,vec3(-.17,2.24,0),vec3(-.27,1.9,0),.055,.015),.03);
 a=g*.5*sin(s*.5);
 v=vec3(-.32,1.75+a*.3,-.3);
 d=sm(d,cap(p,vec3(-.03,1.98,-.2),vec3(.05,1.72,-.36),.1,.1)-n,.04);
 d=sm(d,cap(p,vec3(.05,1.72,-.36),v,.11,.05),.04);
 d=sm(d,cap(p,vec3(-.03,1.98,.2),vec3(.2,1.8,.32),.1,.09)-n,.04);
 vec3 e=normalize(vec3(.75,.75+a,.12));
 d=min(d,cap(p,v-e*.45,v+e*1.25,.02,.02));
 v=p-v-e*1.4;v.xy*=rot(.78+a*.5);
 d=min(d,max(ell(v,vec3(.27,.1,.03)),-length(v.xy-vec2(.1,.13))+.12));
 add(d*.85,3);
}
void bird(vec3 p){
 float b=length(p-vec3(0,1.35,0))-(A>0.?2.6:1.9);if(b>.3){add(b,2);return;}
 // bench
 float d=max(max(abs(p.x)-1.2,abs(p.z)-.5),abs(p.y-.42)-.05-.02*sin(p.x*18.))-.02,g=A>0.?.5-.5*cos(A*.785):0.,a,r,k;
 vec3 q=vec3(abs(p.x)-1.,p.y,abs(p.z)-.35);
 d=min(d,cap(q,vec3(0,.4,0),vec3(.08,0,.03),.09,.05));
 add(d*.8,2);
 // body and neck, covered in scales
 k=g*.12*sin(A*4.7);
 d=ell(p-vec3(-.4,.8,0),vec3(.6,.3,.33));
 d=sm(d,cap(p,vec3(-.8,.9,0),vec3(-1.12,1.4,0),.2,.14),.12);
 d=sm(d,cap(p,vec3(-1.12,1.4,0),vec3(-.88+k,1.95,0),.14,.1),.12);
 d-=.012*abs(sin(p.y*26.+p.x*20.)*sin(p.y*26.-p.x*20.));
 d=sm(d,ell(p-vec3(-.95+k,2.02,0),vec3(.17,.12,.11)),.05);
 d=min(d,cap(p,vec3(-1.05+k,2.,0),vec3(-1.34+k,1.88,0),.055,.012));
 d=min(d,cap(p,vec3(-.9+k,2.1,0),vec3(-.82+k,2.36,0),.03,.055));
 add(d*.8,2);
 // tail: a fan of curls that ends in a spiral
 q=p-vec3(-.25,.75,.12);
 r=length(q.xy);a=atan(q.y,q.x);
 k=a*8.-3.*log(r+.05)+g*2.*sin(A*2.);
 float o=1.75+.06*sin(a*24.)+g*.5;
 d=max(max(r-o,.35-r),max(-.12-a,a-1.95-g*1.2));
 d=max(d,(.5+.32*g-abs(sin(k)))*.09*r);
 d=max(d,(.22-abs(sin(r*13.+k)))*.05);
 d=max(d,abs(q.z+.1*r*r-.05)-.05-.03*abs(sin(k)));
 b=max(abs(r-o),max(-.12-a,a-1.95-g*1.2));
 d=min(d,length(vec2(b,q.z+.1*r*r-.05))-.06);
 add(d*.6,2);
 q=p-vec3(1.05,.98,-.08);
 r=length(q.xy);a=atan(q.y,q.x);
 d=max((abs(fract(r/.2-a/6.2832+g*A)-.5)-.24)*.2,r-.52);
 add(max(d,abs(q.z)-.1-.05*(1.-r))*.8,2);
 // the couple
 for(int i=0;i<2;i++){
  q=p-vec3(float(i)*.42-.15,.48,-.36);if(i>0)q.x=-q.x;
  k=.04*sin(A*3.+float(i));
  d=sm(cap(q,vec3(-.02,.15,0),vec3(.03+k,.5,0),.15,.11),cap(q,vec3(-.1,.08,-.05),vec3(.25,.06,-.12),.12,.06),.08);
  d=sm(d,cap(q,vec3(.03+k,.5,0),vec3(.05+k,.68,0),.05,.05),.05);
  d=min(d,ell(q-vec3(.07+k,.75,0),vec3(.085,.11,.085)));
  d=min(d,cap(q,vec3(.03+k,.84,0),vec3(k,.95,0),.07,.025));
  d=sm(d,cap(q,vec3(.05+k,.5,-.08),vec3(.17,.55,-.12),.05,.03),.03);
  add(d,i>0?2:1);
 }
}
void budai(vec3 p){
 float b=length(p-vec3(0,1.6,0))-1.8;if(b>.3){add(b,8);return;}
 add(ell(p-vec3(0,.22,0),vec3(.45,.26,.4)),8);
 float g=A>0.?1.:0.,s=A*4.7124,d,n;
 p.y-=.36+g*.08*abs(sin(s));
 p.x+=g*.13*sin(s)*p.y;
 vec3 q=vec3(abs(p.x),p.yz);
 n=.014*sin(p.x*26.+sin(p.y*5.)*2.);
 d=cap(q,vec3(.2,.15,0),vec3(.2,.85,0),.24,.22)-n;
 d=sm(d,ell(p-vec3(0,1.68,.06),vec3(.44,.4,.3))-n,.1);
 d=sm(d,cap(q,vec3(.36,1.8,.05),vec3(.62,2.2,0),.17,.15)-n,.08);
 d=max(d,-ell(p-vec3(0,1.45,-.45),vec3(.33,.62,.34)));
 float w=sin(s+1.)*g*.18;
 d=sm(d,ell(p-vec3(0,1.2,-.08),vec3(.46,.44,.4)),.04);
 d=sm(d,ell(q-vec3(.17,1.67,-.13),vec3(.2,.15,.17)),.06);
 d+=.03*exp(-dot(p.xy-vec2(0,1.12),p.xy-vec2(0,1.12))*900.);
 d=sm(d,cap(q,vec3(.6,2.2,0),vec3(.58+w,2.62,-.02),.09,.065),.03);
 d=min(d,ell(q-vec3(.58+w,2.74,-.02),vec3(.07,.12,.05)));
 // laughing head
 vec3 h=q-vec3(0,2.17,-.08);
 float f=ell(h,vec3(.235,.25,.24));
 f=sm(f,ell(h-vec3(.1,-.05,-.16),vec3(.1,.08,.08)),.05);
 f=sm(f,ell(h-vec3(0,-.02,-.24),vec3(.045,.04,.04)),.02);
 f=sm(f,ell(h-vec3(0,-.2,-.12),vec3(.14,.09,.12)),.05);
 f=max(f,-ell(h-vec3(0,-.115+h.x*h.x*4.,-.25),vec3(.1,.026,.07)));
 f=max(f,-ell(h-vec3(.09,.04-h.x*h.x*2.,-.215),vec3(.05,.01,.05)));
 f=min(f,cap(h,vec3(.24,.05,.02),vec3(.27,-.2,0),.035,.05));
 d=sm(d,f,.03);
 // beads
 n=length(q.xy-vec2(0,1.74));f=mod(atan(q.x,1.74-q.y)+.1,.2)-.1;
 d=min(d,length(vec3(f*n,n-.3,p.z+.39-.6*q.x*q.x-.25*max(0.,q.y-1.6)))-.035);
 add(d*.85,8);
}
float map(vec3 p){
 H=9.;
 add(p.z<-2.4?length(max(vec2(p.y,-2.4-p.z),0.)):p.y,5);
 add(3.-p.z,6);
 if(W<1)buddha(p-vec3(0,0,.7));
 vec3 q=p-vec3(1.75,0,-.7);
 if(W<2)rider(q);
 q=p-vec3(-2.75,0,.2);
 if(W<1||W==2)bird(q);
 if(W<1||W>2)budai(p-vec3(3.7,0,.9));
 if(!Q)for(int i=0;i<2;i++){
  q=p-vec3(float(i)*8.6-4.3,5.1,-.4);
  float a=atan(q.x,q.z),r=length(q.xz)*(1.-.03*cos(a*6.));
  add(max(abs(r-1.25+.42*q.y)-.02,max(q.y-1.6,-q.y-.35-.22*abs(cos(a*3.))))*.7,7);
 }
 return H;
}
vec3 lamp(int i){return vec3(float(i)*8.6-4.3,4.9,-.4);}
void main(){
 T=R.z;A=0.;
 int s=int(T/8.),i,j;
 float u=T/8.-float(s),t,d,a,b,k;
 // eye, target, focal length and drift
 vec3 e=vec3(0,2.1,-9.6),c=vec3(0,2.35,.3),v=vec3(0,0,1.2);
 float F=2.1;
 if(s==1)e=vec3(-1.6,2.,-8.),v=vec3(2.2,.2,1.);
 if(s==2)e=vec3(-1.1,2.35,-2.9),c=vec3(0,2.5,.36),v=vec3(.8,.2,.3),F=2.7;
 if(s==3)e=vec3(-1.3,.7,-2.9),c=vec3(-.1,.5+u*1.,-.2),v=vec3(-.4,.9,0),F=2.;
 if(s==4)e=vec3(.6,1.5,-5.2),c=vec3(1.75,1.6,-.9),v=vec3(1.4,.3,.3),F=2.2;
 if(s==5)e=vec3(-.3,2.2,-3.3),c=vec3(1.15,2.25,-.9),v=vec3(.5,.1,0),F=2.5;
 if(s==6)e=vec3(-4.4,1.3,-4.),c=vec3(-2.7,1.4,0),v=vec3(1.7,.4,.2),F=1.9;
 if(s==7)e=vec3(4.9,2.2,-3.2),c=vec3(3.7,2.05,.5),v=vec3(-.8,.2,.4),F=2.;
 if(s>7)e=vec3(0,1.8,-7.6),c=vec3(0,2.7,2.),v=vec3(.4,.2,.6);
 if(s==9)e=vec3(-.4,2.1,-5.4),c=vec3(0,3.1,3),v=vec3(.5,.3,.3),F=1.9;
 if(s==10)e=vec3(.2,2.1,-5.),c=vec3(-.7,3.,3),v=vec3(-.5,.2,.3),F=1.9;
 if(s==11)e=vec3(1.4,2.1,-5.),c=vec3(2.2,3.,3),v=vec3(.4,.2,.3),F=1.9;
 if(s==12)v.z=1.6;
 if(s==13)e=vec3(0,2.4,-5.),c=vec3(0,2.3,.3),v=vec3(0,0,-3.),F=1.9;
 e+=v*u;
 vec3 z=normalize(c-e),x=normalize(vec3(z.z,0,-z.x)),r,p,n=vec3(0),o,l,w,q,g;
 r=mat3(x,cross(z,x),z)*normalize(vec3((gl_FragCoord.xy*2.-R.xy)/R.y,F));
 // lights
 E.x=T<8.?step(5.6,T)*(.35+.65*step(.4,fract(T*T*.6))):step(T,57.);
 E.y=T<7.2?step(6.4,T)*step(.5,fract(T*5.3)):step(T,59.);
 bool live=T>60.&&T<106.;
 L[0]=lamp(0);L[1]=lamp(1);
 if(T>60.){
  // one light comes down and walks round
  a=(T-60.)*.3927;
  L[0]=vec3(3.*sin(a),1.1+.4*sin(a*.7),-4.8);
  a=.35*sin(T*.8);
  if(s==9)L[0]=vec3(3.1+a,.7,-4.);
  if(s==10)L[0]=vec3(-5.3+a*.5,.5,-3.2);
  if(s==11)L[0]=vec3(5.7+a*.5,.6,-1.9);
  E=vec3(1.3*smoothstep(60.,63.,T)*step(T,106.),0,0);
  if(T>106.)L[0]=vec3(-9.+(T-106.)*3.4,3.,-6.),E.x=.5*smoothstep(106.5,108.,T)*smoothstep(112.,110.,T);
 }
 // One loop with one call of map(), which keeps the compiler quick.
 // 0 the view, 1-4 the normal, 5-7 occlusion, 8 the shadows
 int f0=0,m=0;vec2 U=vec2(0);
 t=0.;a=0.;i=0;j=0;float D=0.,h=1.;
 bool go=true;l=vec3(0);
 for(int y=0;y<440;y++){
  if(f0>7&&go){
   l=(j<1?L[0]:L[1])-p;D=length(l);l/=D;t=.03;h=1.;go=false;i=0;
   if((j<1?E.x:E.y)<=0.||dot(n,l)<=0.)h=0.;
  }
  g=vec3((f0+2>>1)&1,f0-1>>1&1,f0-1&1)*2.-1.;
  Q=f0>7;
  A=Q&&m==6&&live?T-60.:0.;W=A>0.&&s>8&&s<12?s-8:0;
  d=map(f0<1?e+r*t:f0<5?p+g*.0007*D:f0<8?p+n*float(f0-4)*.09:p+n*.01+l*t);
  i++;
  if(f0<1){
   if(d<.0006*t||t>30.||i>150){if(t>30.||M==7){m=M;p=e+r*t;break;}m=M;p=e+r*t;D=t;f0=1;}
   else t+=d*.85;
  }else if(f0<5){n+=g*d;if(f0++>3)n=normalize(n);}
  else if(f0<8){a+=max(0.,float(f0-4)*.09-d)/float(f0-4);f0++;}
  else{
   h=min(h,(m==6?45.:14.)*d/t);t+=clamp(d*.9,.012,.6);
   if(h<.004||t>D||i>60){if(j<1)U.x=h;else U.y=h;go=true;if(++j>1)break;}
  }
 }
 vec3 C=vec3(0);
 if(f0>0||m==7){
  if(m==7)C=vec3(1.,.72,.4)*(p.x<0.?E.x:E.y)*(T>60.?0.:1.)*(1.1+1.2*smoothstep(5.7,4.7,p.y))*(.75+.25*abs(cos(atan(p.x-sign(p.x)*4.3,p.z+.4)*3.)))+.004;
  else{
   k=noise(p*4.)*.5+noise(p*11.)*.3+noise(p*37.)*.2;
   // metal colour, roughness
   vec3 f=vec3(1.,.68,.24);float ro=.3,me=1.;
   if(m==1)f=mix(f,vec3(.32,.13,.06),smoothstep(.56,.68,k)),ro=.26+.4*k;
   if(m==2)f=mix(vec3(.2,.13,.08),vec3(.85,.58,.24),smoothstep(.5,.72,k+.1*n.y)),ro=.42;
   if(m==3)k=noise(p*vec3(3,26,26)),f=mix(vec3(.3,.1,.03),vec3(.55,.23,.08),k),ro=.36,me=0.;
   if(m==8)f=mix(vec3(.11,.05,.03),vec3(.2,.1,.06),noise(p*vec3(22,3,22))),ro=.33,me=0.;
   if(m==4)f=vec3(.02,.025,.07),ro=.35,me=0.;
   if(m==5)f=vec3(.42,.4,.37)*(.8+.3*k),ro=.45,me=0.;
   if(m==6)f=mix(vec3(.05,.045,.06),vec3(.3,.15,.12),live?1.:.12)*(.75+.4*k),ro=.9,me=0.;
   // painted face
   q=p-vec3(0,0,.7);q.x=abs(q.x);
   if(m==1&&q.x<.3&&q.z<-.1){
    b=smoothstep(.007,.003,abs(q.y-2.632-.03*sin((q.x-.04)*20.)))*step(.04,q.x)*step(q.x,.19);
    b=max(b,smoothstep(.008,.004,abs(q.y-2.735-.035*sin(q.x*15.)))*step(.03,q.x)*step(q.x,.2));
    f=mix(f,vec3(.02,.015,.03),b);me*=1.-b;
    b=smoothstep(.09,.07,length((q.xy-vec2(0,2.455+q.x*q.x*2.))*vec2(1,3.2)));
    f=mix(f,vec3(.55,.09,.05),b*.6);me*=1.-b;
   }
   // occlusion
   a=exp(-a*4.);
   vec3 S=mix(vec3(.04),f,me),B=f*(1.-me);
   C=(B*.35+S*.12)*a*vec3(.05,.055,.075);
   for(j=0;j<2;j++)if(E[j]>0.){
    l=L[j]-p;D=length(l);l/=D;
    b=max(dot(n,l),0.);
    h=clamp(U[j],0.,1.);h*=h*(3.-2.*h);
    if(s>8&&s<12&&m!=6)h*=.4;
    // the shade throws its light down
    if(T<60.)h*=smoothstep(.15,.75,l.y);
    w=normalize(l-r);
    k=ro*ro;k*=k;d=max(dot(n,w),0.);d=d*d*(k-1.)+1.;
    vec3 sp=(S+(1.-S)*pow(1.-max(dot(w,l),0.),5.))*k/(d*d)*.25/max(.1,dot(l,w)*dot(l,w)*(ro+.5));
    C+=(B+sp)*b*h*E[j]*vec3(1.,.7,.4)*(T>60.?30.:34.)/(D*D);
    // the shade mirrored in the gold
    o=reflect(r,n);
    C+=S*E[j]*vec3(1.,.7,.4)*a*(1.6*pow(max(dot(o,l),0.),mix(30.,5.,ro))+.22*max(0.,-o.y+.25)+.05);
   }
   // the street, cold, from the front
   o=reflect(r,n);
   if(m<6||m>6)C+=S*a*vec3(.12,.2,.42)*pow(max(0.,-o.z),3.)*(.12+.4*smoothstep(.9,1.,sin(o.x*9.+T*.6)));
  }
  t=length(p-e);
 }
 // focus is on the target
 O=vec4(C,dot(p-e,z)/length(c-e));
}
