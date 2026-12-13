#version 300 es
precision highp float;
out vec4 O;

vec2 dry,send,wd=vec2(.998,1.002);
float S(float a,float b,float x){return smoothstep(a,b,x);}
float hz(float n){return 258.9*exp2(n/12.);}
float env(float v,float d,float a){return S(0.,a,v)*S(0.,.022,max(0.,d-v));}
void mix2(vec2 s,float d,float w){dry+=s*d;send+=s*w;}

int rootOf(int bar,int p){
 return p>14?16:int[16](0,8,3,10,8,5,23,23,8,3,10,16,8,10,16,16)[(p==6||p==7||p==10?4:p>10&&p<14?8:p==14?12:0)+bar%4];
}

float deg(int d,bool maj){
 int o=d/7,k=d%7;
 if(k<0){k+=7;o--;}
 int s=int[7](0,2,3,5,7,8,10)[k];
 if(maj)s=k==2?4:k==5?9:k==6?11:s;
 return float(s+o*12);
}

void main(){
 float sm=floor(gl_FragCoord.x)+4096.*floor(gl_FragCoord.y),t=sm/48e3,a=sm/2e4,x=fract(a)*5./12.,u=mod(a,16.);
 int bar=int(a*.25),p=bar/4,rm=rootOf(bar,p),rt=rm&15;
 bool d2=p>10&&p<14,drop=(p>3&&p<8)||d2,brk=p>7&&p<11,maj=rm>15;
 float root=float(rt),bv=mod(a,4.)*5./12.,ns=fract(sin(dot(gl_FragCoord.xy,vec2(13,78)))*4e4)*2.-1.;
 dry=send=vec2(0);
 vec2 pad=vec2(0);

 for(int i=0;i<5;i++){
  float iv=float(int[5](12,19,24,27+(rt>0||maj?1:0),31-(rt==7?1:0))[i]),pn=.32*sin(float(i)*1.9+bv);
  vec2 ph=bv*hz(root+iv)*wd*wd;
  pad+=(sin(ph+.2*sin(bv*11.+float(i)))+.5*sin(ph*2.)+.28*sin(ph*3.))*vec2(.7+pn,.7-pn);
 }
 float pe=S(0.,.26,bv)*S(0.,.22,1.67-bv);
 mix2(pad*pe*(p<1?.046:drop?.056:p>13?.08:.064),.35,1.);
 if(p<2||p==8||p==9||p>13)dry+=.13*sin(bv*hz(root)*1.3)*pe*(p>13?.7:1.);

 for(int i=0;i<7;i++){
  float r2=(p>1&&!brk&&p<14)?4.:2.,j=floor(a*r2)-float(i);
  if(j<0.)continue;
  float v=(a*r2-j)*5./(12.*r2);
  int bj=int(j/(4.*r2)),pj=bj/4;
  if((pj<1&&int(j)%4>0)||(pj>14&&int(j)%2>0))continue;
  int pat=int[16](0,4,7,9,11,9,7,4,2,5,7,11,14,11,9,7)[int(mod(j,16.))];
  vec2 ph=hz(deg(pat+(pj>10?2:0),rootOf(bj,pj)>15)+36.)*v*wd,pn=vec2(.5+.4*sin(j*1.7),.5-.4*sin(j*1.7));
  float idx=(brk?2.8:1.9)*exp(-v*(brk?4.5:8.)),am=(pj<1?.095:brk?.155:drop?.108:.13)*exp(-v*(brk?2.3:4.5))*env(v,1.3,.003);
  mix2((sin(ph+idx*sin(ph*(brk?3.:2.)))+.38*sin(ph*2.))*pn*am,.65,.55);
 }

 if((p>1&&p<8)||p==10||d2){
  float r2=drop?4.:2.,j=floor(a*r2),v=(a*r2-j)*5./(12.*r2);
  int s16=int(mod(a*4.,16.));
  vec2 ph=hz(root+((drop&&(s16%4==2||s16==15))?12.:0.))*v*wd;
  float ct=(p<4?.9+1.1*(a-8.)/8.:p==10?1.+1.8*u/16.:d2?2.8:2.3)*exp(-v*6.5);
  vec2 sg=.65*sin(ph)+.62*tanh(2.4*sin(ph*2.+ct*sin(ph*2.)))+.38*tanh(2.*sin(ph*4.+ct*sin(ph*3.)));
  dry+=sg*clamp((p<4?.14*(a-8.)/8.:p==10?.13:d2?.215:.195)*env(v,5./(12.*r2),.004)*(drop?S(0.,.14,x):1.),0.,.25);

  float v16=fract(a*4.)*5./48.,v8=fract(a*2.)*5./24.;
  if(p<4?(s16<1||s16==10):drop&&(s16%4<1||(p>5&&p<8&&s16==10)||(bar%2>0&&s16==14))){
   float kv=s16%2<1?v8:v16;
   dry+=(.58*sin(285.*kv-9.*exp(-kv*52.))*exp(-kv*11.5)+.32*sin(1850.*kv)*exp(-kv*90.)+ns*exp(-kv*120.)*.18)*env(kv,.2,.001);
  }
  if(p<4?s16==12:drop&&(s16==4||s16==12||(bar%4==3&&s16>13))){
   float sv=(s16==4||s16==12)?x:v16,g=s16>13?.5:1.,sn=ns*(exp(-sv*14.)*.62+exp(-abs(sv-.013)*160.)*.38);
   dry+=(sin(1040.*sv-4.*exp(-sv*65.))*exp(-sv*20.)*.38+sn*.82)*env(sv,.2,.001)*g*(p<4?.45:1.);
   send+=sn*.42*env(sv,.2,.001)*g;
  }
  if(drop||p==3){
   float ho=s16%4==2?24.:105.,mt=sin(hz(72.)*v16*1.4)+sin(hz(79.)*v16*1.7);
   mix2((ns*.78+mt*.34)*exp(-v16*ho)*env(v16,.1,.001)*vec2(.9,1.1),p==3?.11:.22,s16%4==2?.09:0.);
  }
  if(p==10){
   float rR=u<8.?2.:u<12.?4.:8.,rv=fract(a*rR)*5./(12.*rR);
   float rh=(ns*.72+sin(1250.*rv-3.5*exp(-rv*70.))*.38)*exp(-rv*21.)*env(rv,.2,.001)*S(0.,15.,u)*.55;
   mix2(vec2(rh),.75,.55);send+=.12*(u/16.)*sin(980.*(exp2(u*.16)-1.)*wd);
  }
 }

 if(drop||p==3||p==14){
  int cur=int[16](7,9,11,10,9,7,5,4,9,12,14,13,11,14,16,14)[((d2||p==14)?8:0)+int(mod(a,8.))];
  vec2 lp=hz(deg(cur,maj)+36.)*x*wd+.32*exp(-x*26.)+.16*sin(x*31.);
  float lg=(p==3?.085*u/16.:p==14?.125:d2?.17:.15)*env(x,5./12.,.012);
  vec2 vc=tanh(1.8*(sin(lp+.65*sin(lp))+.48*sin(lp*2.)+.25*sin(lp*3.)));
  if(d2)vc+=.42*sin(lp*2.+.45*sin(lp*4.));
  mix2(vc*lg,.72,.65);
 }

 int it=p==11?3:p==4||p==7?2:p==1||p==14?1:0;
 float imp=u*5./12.;
 if(it>0&&imp<4.8){
  vec2 gg=(.25*sin(hz(24.)*imp*wd-2.*exp(-imp*12.))+.2*sin(hz(31.)*imp*wd)+.14*sin(hz(40.)*imp*wd))*exp(-imp);
  vec2 ws=ns*exp(-imp*(it>2?1.05:1.5))*vec2(.9,1.1)*(it>2?.38:.28);
  float eI=env(imp,4.8,.003);
  mix2(ws*eI,.45,.7);send+=gg*eI;
  if(it>1)dry+=.28*sin(175.*imp-6.*exp(-imp*26.))*exp(-imp*5.)*env(imp,1.1,.002);
 }

 float dk=p==3||p==10?1.-.92*S(14.2,15.8,u):1.;
 O=vec4((dry+send)*dk,send*dk)*S(0.,1.1,t)*(1.-S(101.5,106.1,t));
}
