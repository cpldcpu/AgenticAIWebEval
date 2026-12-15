#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;
const float BT=1.8;
float t,b,u;
vec2 P;
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f*=f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float aa(float d){return ss(.0017,-.0017,d);}
float circ(vec2 p,vec2 c,float r){return length(p-c)-r;}
float ell(vec2 p,vec2 c,vec2 r){p-=c;return (length(p/r)-1.)*min(r.x,r.y);}
float seg(vec2 p,vec2 a,vec2 b){vec2 pa=p-a,ba=b-a;float h=sat(dot(pa,ba)/dot(ba,ba));return length(pa-ba*h);}
float triU(vec2 q,float w,float h){return max(abs(q.x)+q.y*w/h-w,max(-q.y,q.y-h));}
vec3 gr(vec3 c){return c*(.9+.16*vn(P*170.))+.03*vn(P*620.);}
vec3 P3(vec3 c,float d,vec3 pc){float a=aa(d);c*=1.-.24*ss(.055,0.,d)*(1.-a);return mix(c,gr(pc),a);}
vec3 B3(vec3 c,float d,vec3 pc){float a=ss(-.0017,.0017,d);c*=1.-.26*ss(-.075,0.,d)*(1.-a);return mix(c,gr(pc),a);}
float cloudD(vec2 q){q.x=abs(q.x);float d=min(circ(q,vec2(.050,.004),.040),circ(q,vec2(0.,.020),.055));return max(min(d,circ(q,vec2(.094,-.004),.030)),q.y+.012);}
float sunS(vec2 q,float R0,float spin){float th=atan(q.y,q.x);return length(q)-R0*(.86+.17*abs(fract(th*.15915*9.+spin)-.5)*2.);}
float pines(vec2 p,float sc,float sp,float hh,float w,float gy,float seed){
 float x=p.x+sc; float ix=floor(x/sp);
 vec2 q=vec2((fract(x/sp)-.5)*sp+(hs(vec2(ix,seed))-.5)*sp*.18,p.y-gy);
 float h=hh*(.78+.4*hs(vec2(ix,seed+5.)));
 float d=triU(q,w,h*.5);
 d=min(d,triU(q-vec2(0,h*.24),w*.76,h*.52));
 return min(d,triU(q-vec2(0,h*.46),w*.5,h*.54));
}
float fox(vec2 q,float ph){
 float d=ell(q,vec2(0.,.135),vec2(.118,.058));
 d=min(d,ell(q,vec2(.095,.150),vec2(.06,.052)));
 d=min(d,circ(q,vec2(.128,.186),.046));
 d=min(d,seg(q,vec2(.15,.176),vec2(.212,.166))-.016);
 vec2 e=rot(.22)*(q-vec2(.10,.218));
 d=min(d,triU(e,.019,.048));
 e=rot(-.18)*(q-vec2(.142,.214));
 return min(d,triU(e,.018,.044));
}
float ftail(vec2 q,float ph){float sw=.03*sin(ph*.5);return min(seg(q,vec2(-.085,.158),vec2(-.165,.196+sw))-.032,seg(q,vec2(-.165,.196+sw),vec2(-.228,.258+sw*1.5))-.023);}
float fleg(vec2 q,vec2 h,float a){
 vec2 k=h+vec2(.048*sin(a),-.056+.012*cos(a));
 vec2 f=h+vec2(.092*sin(a)+.022*sin(2.*a),-.106+.016*abs(cos(a)));
 return min(seg(q,h,k),seg(q,k,f))-.015;
}
float legs(vec2 q,float ph){return min(min(fleg(q,vec2(-.075,.108),ph),fleg(q,vec2(-.052,.108),ph+1.5)),min(fleg(q,vec2(.075,.108),ph+3.1416),fleg(q,vec2(.052,.108),ph+4.6416)));}
float birdB(vec2 q){
 float d=ell(q,vec2(0.),vec2(.052,.026));
 d=min(d,circ(q,vec2(.046,.012),.021));
 d=min(d,seg(q,vec2(.062,.013),vec2(.094,.010))-.007);
 d=min(d,seg(q,vec2(-.046,.002),vec2(-.098,.014))-.011);
 return min(d,seg(q,vec2(-.046,0.),vec2(-.092,-.010))-.010);
}
float birdW(vec2 q,float flap){return ell(rot(-.20-.95*flap)*(q-vec2(-.004,.010)),vec2(0.,.030),vec2(.044,.016));}
float rw(float x,float f,float ph){return 1.-abs(fract(x*f+ph)*2.-1.);}
float hillY(float x,float y0,float a,float f,float ph,float a2,float f2){return y0+a*sin(x*f+ph)+a2*sin(x*f2+ph*1.7);}
float mtTop(float x,float y0,float a,float f,float ph){return y0+a*(rw(x,f,ph)+.42*rw(x,f*2.3,ph*1.7)+.22*rw(x,f*4.1,ph*.6));}
void main(){
 P=(gl_FragCoord.xy-.5*R.xy)/R.y;
 t=abs(R.z);
 b=t/BT;
 int act=min(5,int(b/8.));
 float ta=t-float(act)*14.4;
 u=ta/14.4;
 vec3 col=vec3(.92,.88,.80);
 vec3 foxC=vec3(.85,.31,.12),foxL=vec3(.60,.17,.08),cream=vec3(.97,.92,.80),ink=vec3(.09,.10,.13);
 vec3 birdC=vec3(.13,.47,.45),birdWc=vec3(.97,.94,.84);
 // ---- puppets state ----
 float fX=0.,fY=-.13,fPh=t*17.;
 float bX=.3,bY=.1,bFl=.5*sin(t*22.)+.5;
 float fsc=0.;
 if(act==0){fsc=ta*.22;fX=mix(-1.02,-.04,ss(0.,3.4,ta))+.05*sin(ta*1.8);fY=hillY(fsc+fX,-.13,.025,2.6,.4,.012,5.1);bX=fX+.36+.05*sin(ta*2.3);bY=fY+.26+.05*sin(ta*3.4);}
 else if(act==1){fsc=ta*.6;fX=.04+.07*sin(ta*1.5);fY=hillY(fsc+fX,-.145,.05,1.7,.5,.02,3.9)+.018*abs(sin(t*15.));bX=.38+.16*sin(ta*1.15);bY=-.03+.10*sin(ta*2.1)+.05;}
 else if(act==2){fsc=ta*.27;fX=mix(-.34,.04,ss(0.,2.2,ta))+.05*sin(ta*1.6);fY=hillY(fsc+fX,-.125,.045,1.9,2.,.018,4.3)+.015*abs(sin(t*16.));bX=.48+.09*sin(ta*1.7);bY=.13+.07*sin(ta*2.5);}
 else if(act==3){fsc=ta*.58;fX=mix(-.42,.22,ss(0.,7.5,ta));float jt=sat((ta-6.2)/2.3);fY=hillY(fsc+fX,-.135,.04,2.1,1.,.015,4.7)+sin(jt*3.14159)*.26*step(.001,jt)*step(jt,.999);fPh=t*20.;bX=fX+.34+.03*sin(ta*6.);bY=fY+.27+.07*sin(ta*4.5);bFl=.5*sin(t*30.)+.5;}
 else if(act==4){fsc=ta*.34;fX=.02+.07*sin(ta*1.2);fY=hillY(fsc+fX,-.145,.05,1.5,.8,.02,3.3)+.012*abs(sin(t*12.));bX=fX+.31+.10*sin(ta*1.8);bY=fY+.27+.06*sin(ta*2.8);bFl=.5*sin(t*16.)+.5;}
 else{fsc=ta*.10;fX=-.05;fPh=t*7.;fY=hillY(fsc,-.155,.05,1.4,1.,.02,3.1);bX=.27+.08*sin(ta*1.4);bY=fY+.29+.05*sin(ta*2.1);bFl=.5*sin(t*14.)+.5;}
 float cc,ci; vec2 cq,sq;
 // ================= ACT 0 : FOREST =================
 if(act==0){
  col=vec3(.99,.93,.78);
  col=B3(col,P.y-(.10+.035*sin(P.x*2.1+fsc*.05)),vec3(.99,.88,.60));
  col=B3(col,-(P.y-(.30+.03*sin(P.x*1.7+1.))),vec3(.86,.92,.80));
  sq=P-vec2(.52,.26);
  col=P3(col,sunS(sq,.115,t*.07),vec3(.98,.78,.30));
  cc=(P.x-fsc*.06)/1.05; ci=floor(cc);
  cq=vec2((fract(cc)-.5)*1.05,P.y-.34-(hs(vec2(ci,7.))-.5)*.06);
  col=P3(col,cloudD(cq),vec3(.99,.96,.90));
  cc=(P.x-fsc*.12)/.85+.4; ci=floor(cc);
  cq=vec2((fract(cc)-.5)*.85,P.y-.19-(hs(vec2(ci,3.))-.5)*.05);
  col=P3(col,cloudD(cq),vec3(.95,.93,.88));
  col=P3(col,P.y-hillY(P.x+fsc*.18,.02,.075,1.1,.3,.03,2.3),vec3(.55,.73,.66));
  float t2=hillY(P.x+fsc*.45,-.06,.06,1.4,1.2,.025,3.1);
  col=P3(col,min(P.y-t2,pines(P,fsc*.9,.17,.26,.06,t2+.02,2.)),vec3(.16,.40,.34));
  col=P3(col,min(P.y-t2,pines(P,fsc*.6,.30,.20,.05,t2+.01,9.)),vec3(.24,.50,.38));
  float t3=hillY(P.x+fsc,-.10,.025,2.2,.5,.012,4.6);
  col=P3(col,P.y-t3,vec3(.10,.25,.24));
  col=P3(col,pines(P,fsc*1.25,.26,.20,.062,t3+.02,4.),vec3(.13,.32,.27));
 }
 // ================= ACT 1 : PASS =================
 else if(act==1){
  col=B3(vec3(.99,.95,.86),-(P.y-.34),vec3(.96,.82,.72));
  col=B3(col,-(P.y-(.22+.02*sin(P.x*3.+fsc*.1))),vec3(.99,.88,.66));
  col=P3(col,circ(P-vec2(.16,.20),vec2(0.),.095),vec3(.90,.33,.19));
  cc=(P.x-fsc*.05)/1.; ci=floor(cc);
  cq=vec2((fract(cc)-.5),P.y-.30-(hs(vec2(ci,1.))-.5)*.07);
  col=P3(col,cloudD(cq*1.1),vec3(.98,.94,.86));
  col=P3(col,P.y-mtTop(P.x+fsc*.12,0.,.17,1.3,.1),vec3(.70,.62,.74));
  col=P3(col,P.y-mtTop(P.x+fsc*.28,-.07,.16,.9,.45),vec3(.45,.37,.56));
  col=P3(col,P.y-mtTop(P.x+fsc*.5,-.14,.12,.62,.8),vec3(.24,.24,.40));
  float t4=hillY(P.x+fsc,-.135,.035,1.6,.5,.018,3.9);
  col=P3(col,P.y-t4,vec3(.10,.20,.27));
  col=P3(col,pines(P,fsc*1.2,.30,.15,.06,t4+.01,6.),vec3(.08,.17,.23));
  col=mix(col,vec3(.97,.94,.86),.13*ss(.97,.995,sin((P.x-fsc*1.8)*7.+P.y*14.+t*3.))*ss(.05,.2,P.y)*ss(.45,.32,P.y));
 }
 // ================= ACT 2 : MILL =================
 else if(act==2){
  col=vec3(.99,.90,.68);
  col=B3(col,P.y-(.12+.02*sin(P.x*2.+fsc*.05)),vec3(.98,.80,.45));
  col=B3(col,-(P.y-.33),vec3(.99,.90,.62));
  col=P3(col,sunS(P-vec2(-.5,.24),.10,t*.05),vec3(.99,.80,.36));
  cc=(P.x-fsc*.06)/.95; ci=floor(cc);
  cq=vec2((fract(cc)-.5)*.95,P.y-.30-(hs(vec2(ci,2.))-.5)*.06);
  col=P3(col,cloudD(cq),vec3(.99,.95,.84));
  col=P3(col,P.y-hillY(P.x+fsc*.15,-.02,.085,1.0,2.2,.04,2.2),vec3(.87,.64,.27));
  float t2=hillY(P.x+fsc*.4,-.10,.06,1.5,.6,.03,3.3);
  col=P3(col,P.y-t2,vec3(.47,.53,.26));
  float wgy=hillY(.50+fsc*.4,-.10,.06,1.5,.6,.03,3.3);
  vec2 mc=P-vec2(.50,wgy);
  float twH=.27;
  col=P3(col,max(abs(mc.x)-mix(.094,.054,sat(mc.y/twH)),max(-mc.y,mc.y-twH)),vec3(.96,.90,.78));
  col=P3(col,max(abs(mc.x)-.07,max(abs(mc.y-.276)-.009,0.)),vec3(.30,.20,.15));
  col=P3(col,triU(vec2(mc.x,twH+.022-mc.y),.072,.072),vec3(.72,.24,.16));
  col=P3(col,max(abs(mc.x)-.022,abs(mc.y-.04)-.038),vec3(.30,.20,.15));
  col=P3(col,max(abs(mc.x)-.013,abs(mc.y-.178)-.019),ink);
  vec2 hub=mc-vec2(0.,twH+.03);
  float sd=1e3,sv=1e3; float ang=t*1.4;
  for(int i=0;i<4;i++){
   float a=ang+float(i)*1.5708;
   vec2 lq=rot(a)*hub;
   sd=min(sd,seg(lq,vec2(0.),vec2(.175,0.))-.009);
   vec2 bq=lq-vec2(.128,-.029);
   sv=min(sv,max(abs(bq.x)-.056,abs(bq.y)-.026));
  }
  col=P3(col,sv,vec3(.93,.87,.72));
  col=P3(col,sd,vec3(.17,.25,.28));
  col=P3(col,circ(hub,vec2(0.),.019),vec3(.72,.24,.16));
  float t3=hillY(P.x+fsc*.65,-.17,.04,2.0,.8,.025,4.1);
  col=P3(col,P.y-t3,vec3(.18,.29,.17));
  col=P3(col,pines(P,fsc*1.1,.34,.16,.06,t3+.01,5.),vec3(.14,.24,.15));
 }
 // ================= ACT 3 : STORM =================
 else if(act==3){
  col=vec3(.30,.25,.42);
  col=B3(col,P.y-(.02+.04*sin(P.x*1.8+fsc*.06)),vec3(.17,.15,.31));
  col=B3(col,-(P.y-.22),vec3(.40,.31,.46));
  cc=(P.x-fsc*.15)/.9; ci=floor(cc);
  cq=vec2((fract(cc)-.5)*.9,P.y-.26-(hs(vec2(ci,4.))-.5)*.05);
  col=P3(col,cloudD(cq*1.2),vec3(.24,.20,.35));
  cc=(P.x-fsc*.28)/.7+.5; ci=floor(cc);
  cq=vec2((fract(cc)-.5)*.7,P.y-.12-(hs(vec2(ci,8.))-.5)*.05);
  col=P3(col,cloudD(cq*1.35),vec3(.15,.13,.25));
  float lt1=ta-4.2,lt2=ta-10.6;
  float fl=exp(-max(lt1,0.)*11.)*step(0.,lt1)+exp(-max(lt2,0.)*11.)*step(0.,lt2)*.8;
  vec2 b0=vec2(.34-fsc*.1,.36),b1=vec2(.30-fsc*.1,.24),b2=vec2(.36-fsc*.1,.17),b3=vec2(.28-fsc*.1,.04);
  float bd=min(min(seg(P,b0,b1),seg(P,b1,b2)),seg(P,b2,b3))-.008;
  if(lt1>0.&&lt1<1.5||lt2>0.&&lt2<1.5)col=P3(col,bd,vec3(.99,.93,.55));
  col+=vec3(.06,.05,.09)*fl;
  col=P3(col,P.y-mtTop(P.x+fsc*.25,-.04,.15,.8,.3),vec3(.24,.23,.36));
  col=P3(col,P.y-mtTop(P.x+fsc*.55,-.14,.13,.55,.7),vec3(.14,.14,.25));
  float t4=hillY(P.x+fsc,-.15,.04,2.1,1.,.015,4.7);
  col=P3(col,P.y-t4,vec3(.07,.08,.15));
  float shear=(.10*sin(t*5.)+.06*sin(t*9.))*ss(t4,t4+.14,P.y);
  col=P3(col,pines(P+vec2(shear,0.),fsc*1.2,.30,.17,.06,t4+.01,3.),vec3(.06,.07,.13));
 }
 // ================= ACT 4 : NIGHT =================
 else if(act==4){
  col=vec3(.07,.12,.22);
  col=B3(col,P.y-(.10+.03*sin(P.x*1.6+fsc*.05)),vec3(.05,.08,.17));
  col=B3(col,-(P.y-.26),vec3(.10,.17,.32));
  vec2 sg=P*vec2(7.,9.)+vec2(-fsc*1.2,0.);
  vec2 gi=floor(sg); vec2 gf=fract(sg)-.5;
  float sr=hs(gi);
  vec2 sp=gf-(vec2(hs(gi+3.),hs(gi+7.))-.5)*.5;
  if(sr>.62)col=mix(col,vec3(.98,.92,.68),ss(.10,.04,abs(sp.x)+abs(sp.y))*(.65+.35*sin(t*2.5+sr*40.))*.9*ss(.30,.15,P.y));
  vec2 mq=P-vec2(.50,.22);
  col=P3(col,max(circ(mq,vec2(0.),.105),-circ(mq-vec2(.05,.03),vec2(0.),.098)),vec3(.98,.93,.74));
  col=P3(col,P.y-hillY(P.x+fsc*.22,0.,.08,1.1,1.4,.03,2.4),vec3(.12,.20,.32));
  float t2=hillY(P.x+fsc*.5,-.09,.06,1.5,.5,.03,3.4);
  col=P3(col,min(P.y-t2,pines(P,fsc*.95,.3,.17,.06,t2+.01,7.)),vec3(.08,.15,.25));
  float t3=hillY(P.x+fsc,-.145,.05,1.5,.8,.02,3.3);
  col=P3(col,min(P.y-t3,pines(P,fsc*1.3,.28,.12,.045,t3+.01,4.)),vec3(.04,.08,.15));
 }
 // ================= ACT 5 : SUNRISE =================
 else{
  col=vec3(.99,.86,.58);
  col=B3(col,P.y-(.06+.025*sin(P.x*1.8+fsc*.06)),vec3(.96,.62,.40));
  col=B3(col,-(P.y-.24),vec3(.99,.76,.44));
  sq=P-vec2(0.,-.055+.17*ss(0.,1.,u));
  float th=atan(sq.y,sq.x);
  float fan=abs(fract(th*.15915*12.+t*.16)-.5)*2.;
  float rd=length(sq)-(.335+.11*fan);
  col=P3(col,max(rd,.20-length(sq)),vec3(.97,.72,.30));
  col=P3(col,length(sq)-.155,vec3(.93,.42,.22));
  cc=(P.x-fsc*.06)/1.1; ci=floor(cc);
  cq=vec2((fract(cc)-.5)*1.1,P.y-.30-(hs(vec2(ci,5.))-.5)*.05);
  col=P3(col,cloudD(cq),vec3(.99,.88,.74));
  col=P3(col,P.y-hillY(P.x+fsc*.18,-.02,.07,1.2,2.,.03,2.5),vec3(.62,.39,.40));
  float t2=hillY(P.x+fsc*.45,-.10,.055,1.5,1.,.025,3.1);
  col=P3(col,min(P.y-t2,pines(P,fsc*.9,.32,.18,.06,t2+.01,8.)),vec3(.25,.31,.30));
  float t3=hillY(P.x+fsc,-.155,.05,1.4,1.,.02,3.1);
  col=P3(col,P.y-t3,vec3(.09,.15,.17));
 }
 // ================= PUPPETS =================
 vec2 fq=P-vec2(fX,fY);
 col=P3(col,ftail(fq,fPh),vec3(.78,.28,.11));
 col=P3(col,legs(fq,fPh),foxL);
 col=P3(col,fox(fq,fPh),foxC);
 col=P3(col,min(ell(fq,vec2(.112,.136),vec2(.032,.034)),triU(rot(.5)*(fq-vec2(.098,.112)),.024,.042)),cream);
 col=P3(col,circ(fq,vec2(.150,.196),.0065),ink);
 col=P3(col,circ(fq,vec2(.214,.166),.008),ink);
 vec2 bq=P-vec2(bX,bY);
 col=P3(col,birdB(bq),birdC);
 col=P3(col,birdW(bq,bFl),birdWc);
 col=P3(col,circ(bq,vec2(.056,.017),.006),ink);
 // ================= FOREGROUND =================
 float fgS=act==0?2.2:act==1?2.6:act==2?1.6:act==3?1.2:act==4?.9:.8;
 float fgB=act==0?-.285:act==1?-.30:act==2?-.29:act==3?-.285:act==4?-.30:-.29;
 float fgY=hillY(P.x+fsc*fgS,fgB,.03,2.3,float(act)*.8,.014,4.4);
 vec3 fgC=act==0?vec3(.05,.13,.13):act==1?vec3(.05,.10,.16):act==2?vec3(.08,.15,.10):act==3?vec3(.05,.06,.11):act==4?vec3(.03,.06,.11):vec3(.04,.08,.10);
 col=P3(col,P.y-fgY,fgC);
 if(act!=3&&act!=4){
  float lx=P.x+fsc*fgS*1.4;
  float ix=floor(lx/.19); float xf=(fract(lx/.19)-.5)*.19;
  vec2 lq=vec2(xf+(hs(vec2(ix,float(act)+2.))-.5)*.05,P.y+.52);
  float hgt=.14+.14*hs(vec2(ix,float(act)+6.));
  float swy=.06*sin(t*1.6+hs(vec2(ix,7.))*6.);
  float ld=min(min(triU(rot(-.30+swy)*lq,hgt*.16,hgt),triU(rot(.05+swy*.5)*lq,hgt*.19,hgt*.9)),triU(rot(.34+swy*.8)*lq,hgt*.15,hgt*.78));
  col=P3(col,ld,fgC*1.5+vec3(.015,.025,.02));
 }
 // ================= TRANSITION SLATS =================
 for(int k=1;k<5;k++){
  float w=b-float(k)*8.;
  if(abs(w)<.5){
   float sx=(P.x+1.08)*7.5;
   float fi=floor(sx); float fx=fract(sx);
   float T=(w+.50)/.43+fi*.035;
   float ytop=.56-T*1.28;
   float cov=ss(-.004,.004,P.y-ytop)*step(fx,.90);
   float cix=mod(fi,6.);
   vec3 scc=cix<1.?vec3(.84,.30,.15):cix<2.?vec3(.95,.90,.78):cix<3.?vec3(.88,.64,.20):cix<4.?vec3(.12,.42,.40):cix<5.?vec3(.12,.18,.24):vec3(.72,.45,.48);
   vec3 sl=gr(scc)*(.75+.25*ss(.90,.80,fx));
   sl*=1.-.3*ss(.06,0.,P.y-ytop);
   col=mix(col,sl,cov);
  }
 }
 // rain in storm, fireflies at night
 if(act==3){
  vec2 rq=vec2((P.x*.88+P.y*.47-t*3.4),(P.x*-.47+P.y*.88)*.35);
  vec2 ri=floor(rq*vec2(24.,8.));
  vec2 rf=fract(rq*vec2(24.,8.))-.5;
  col=mix(col,vec3(.80,.86,.94),step(.55,hs(ri))*ss(.09,.02,abs(rf.x))*ss(.42,.26,abs(rf.y))*.5);
 }
 if(act==4){
  vec2 f2=P*vec2(6.,8.)+vec2(-t*.5,t*.2);
  vec2 fi2=floor(f2); vec2 ff=fract(f2)-.5;
  float fr=hs(fi2);
  vec2 fp=ff-(vec2(hs(fi2+2.),hs(fi2+5.))-.5)*.6-vec2(.03*sin(t*2.+fr*30.),.04*sin(t*1.7+fr*20.));
  col=mix(col,vec3(.99,.82,.35),ss(.07,0.,length(fp))*step(.72,fr)*(.5+.5*sin(t*5.+fr*50.))*.9);
 }
 O=vec4(col,1.);
}
