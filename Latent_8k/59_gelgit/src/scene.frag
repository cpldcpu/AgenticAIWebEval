#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f*=f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float sdBox(vec2 p,vec2 b){vec2 d=abs(p)-b;return length(max(d,0.))+min(max(d.x,d.y),0.);}
float seg(vec2 p,vec2 a,vec2 b){vec2 pa=p-a,ba=b-a;return length(pa-ba*sat(dot(pa,ba)/dot(ba,ba)));}
float tri(float x){return abs(fract(x)-.5)*4.-1.;}
vec3 pal(int i){
 int k=i&7;
 if(k==0)return vec3(.035,.075,.16);
 if(k==1)return vec3(.91,.84,.67);
 if(k==2)return vec3(.62,.12,.075);
 if(k==3)return vec3(.82,.48,.12);
 if(k==4)return vec3(.93,.87,.72);
 if(k==5)return vec3(.055,.38,.40);
 if(k==6)return vec3(.025,.035,.055);
 return vec3(.72,.68,.53);
}
vec2 dc(int i){
 float f=float(i);
 vec2 c=vec2(fract(f*.618033+.13)*1.76-.88,fract(f*.414213+.27)-.5);
 if(i==0)c=vec2(-.12,.03);
 if(i==1)c=vec2(.16,-.08);
 return c;
}
float db(int i){return (float(i)*9.+float((i%3)*3))*.25;}
vec2 warp(vec2 p,float b){
 float w=min(b,24.),c=ss(6.,8.,b),g=ss(12.,14.,b),s=ss(18.,20.,b);
 vec2 q=p;
 q.y+=c*(.026*tri(q.x*3.2+q.y*.15)+.007*sin(q.x*52.));
 q.x+=g*.038*sin(q.y*9.+sin(q.x*4.+w*.4));
 q.y+=g*.012*sin(q.x*17.-w*.35);
 vec2 sc=vec2(4.,3.),id=floor(q*sc),f=fract(q*sc)-.5;
 float a=s*(1.8+2.2*hs(id))*exp(-dot(f,f)*6.)*sin(w*.35+hs(id+vec2(2.))*6.283);
 return (id+.5+rot(a)*f)/sc;
}
vec3 dye(vec2 p,float b){
 vec3 col=vec3(.012,.045,.055)+.012*vec3(.2,.5,.55)*sin(p.x*18.+sin(p.y*13.));
 for(int i=0;i<24;i++){
  float age=b*2.25-db(i);
  if(age>0.){
   float r=(.19+.13*hs(vec2(float(i),3.)))*(1.-exp(-age*2.2));
   vec2 v=p-dc(i);
   float d=length(v)+.0035*sin(atan(v.y,v.x+1e-5)*5.+float(i)*2.)+.002*(vn(p*40.)-.5);
   if(d<r){
    col=pal(i+int(d*46.));
    col=mix(col,pal(i+3),ss(r-.009,r-.001,d)*.55);
    col*=.93+.07*sin(d*210.-float(i)*1.7);
   }
  }
 }
 return col*(.90+.18*vn(p*220.));
}
vec3 size(vec2 p,float t){
 float w=sin(p.x*18.+sin(p.y*13.+t*.4))+sin(p.y*22.-t*.3);
 vec3 c=vec3(.012,.050,.060)*(.82+.12*w);
 return c+.018*pow(vn(p*12.+t*.03),6.);
}
float combSDF(vec2 p,float y){
 vec2 q=p-vec2(0.,y);
 float d=sdBox(q,vec2(.74,.016));
 vec2 tq=vec2((fract(p.x/.085+.5)-.5)*.085,q.y-.052);
 d=min(d,sdBox(tq,vec2(.0028,.052)));
 return min(d,sdBox(q-vec2(0.,.04),vec2(.11,.032)));
}
void main(){
 vec2 p=(gl_FragCoord.xy-.5*R.xy)/R.y;
 float T=abs(R.z),b=T/2.25,pulse=R.w;
 float tray=sdBox(p,vec2(.86,.475));
 vec3 wood=vec3(.12,.055,.025)*(.65+.55*vn(p*vec2(9.,95.)));
 wood*= .75+.25*sin(p.y*180.+vn(p*12.)*4.);
 vec3 pat=dye(warp(p,b),b),blank=size(p,T);
 float lift=ss(26.5,29.5,b);
 vec3 bath=mix(pat,blank,lift);
 bath*=1.+pulse*.16;
 bath+=vec3(.025,.04,.045)*pow(vn(p*9.+vec2(T*.025,-T*.018)),5.)*(1.-lift*.6);
 vec3 col=mix(wood,bath,1.-ss(-.002,.002,tray));
 float rim=1.-ss(.001,.004,abs(tray));
 col=mix(col,vec3(.48,.29,.12),rim*.85);
 // Two comb passes; the teeth trail the spine.
 float ca=ss(6.,6.35,b)*(1.-ss(9.5,10.,b))+ss(12.,12.35,b)*(1.-ss(15.5,16.,b));
 float cy=b<11.?mix(-.66,.66,ss(6.3,9.6,b)):mix(.66,-.66,ss(12.3,15.6,b));
 float cd=combSDF(p,cy),cs=combSDF(p-vec2(.009,-.009),cy);
 col*=1.-.32*(1.-ss(-.003,.014,cs))*ca;
 vec3 metal=vec3(.48,.32,.14)*(.75+.35*vn(p*vec2(90.,12.)));
 metal+=vec3(.25,.22,.16)*(1.-ss(.0,.006,abs(cd)));
 col=mix(col,metal,(1.-ss(-.001,.002,cd))*ca);
 // A stylus draws the nightingale nests.
 float sa=ss(18.,18.4,b)*(1.-ss(23.5,24.,b));
 float a=(b-18.)*2.1;
 vec2 tip=vec2(.52*sin(a*.73),.30*sin(a));
 float rod=seg(p,tip,tip+vec2(.18,.28));
 float handle=sdBox(p-(tip+vec2(.18,.28)),vec2(.018,.065));
 float tool=min(rod-.003,handle);
 col=mix(col,vec3(.09,.045,.022),(1.-ss(-.001,.003,tool))*sa);
 col=mix(col,vec3(.82,.67,.40),(1.-ss(.0005,.002,rod-.001))*sa);
 col+=vec3(.35,.22,.08)*exp(-length(p-tip)*90.)*sa;
 // Paper slides on, then a diagonal peel reveals the transferred print.
 float pin=ss(24.,25.2,b),peel=ss(26.5,29.5,b),po=ss(30.,33.,b);
 vec2 q=rot(-.045*po)*(p-vec2(0.,.035*po));
 q/=1.+.07*po;
 q.y+=(1.-pin)*.65;
 float ps=sdBox(q,vec2(.73,.425))+.0015*(vn(q*95.)-.5);
 float paper=(1.-ss(-.002,.002,ps))*ss(24.,24.15,b);
 float sh=(1.-ss(0.,.035,ps))*(1.-paper)*ss(24.,24.15,b);
 col*=1.-.38*sh;
 vec3 back=vec3(.88,.83,.70)*(.90+.16*vn(q*vec2(180.,240.)));
 vec3 print=back;
 if(paper>.001)print=dye(warp(q,b),b)*(.92+.08*vn(q*260.));
 back=mix(back,print,.10);
 float u=q.x+.55*q.y,front=mix(-.98,1.,peel);
 float rev=1.-ss(front-.018,front+.018,u);
 vec3 pc=mix(back,print,rev);
 float curl=exp(-abs(u-front)*35.)*sin(3.14159*peel);
 pc*=1.-.28*curl;
 pc+=vec3(.16,.12,.07)*exp(-abs(u-front)*70.)*sin(3.14159*peel);
 float edge=1.-ss(.001,.004,abs(ps));
 pc=mix(pc,vec3(.55,.45,.31),edge*.35);
 col=mix(col,pc,paper);
 // Four short drips fall from the lifted sheet.
 float drips=0.;
 for(int j=0;j<4;j++){
  float x=-.48+float(j)*.32,start=27.4+float(j)*.35;
  float len=(.05+.06*hs(vec2(float(j),8.)))*ss(start,start+.8,b)*(1.-ss(31.,34.,b));
  vec2 d=abs(p-vec2(x,-.425-len*.5))-vec2(.0025,len*.5);
  drips+=1.-ss(.001,.004,max(d.x,d.y));
 }
 col=mix(col,vec3(.12,.25,.28),sat(drips)*.55);
 O=vec4(col,1.);
}
