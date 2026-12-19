#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;
float T,B,J,D,HD;
int S,BN;
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float sdBox(vec3 p,vec3 b){vec3 d=abs(p)-b;return length(max(d,0.))+min(max(d.x,max(d.y,d.z)),0.);}
vec2 opU(vec2 a,vec2 b){return a.x<b.x?a:b;}
vec2 map(vec3 p){
 if(S==0&&BN==0){
  vec2 d=vec2(sdBox(p,vec3(2.15,1.25,.035)),1);
  d=opU(d,vec2(max(sdBox(p,vec3(2.50,1.60,.12)),-sdBox(p,vec3(2.15,1.25,.20))),3));
  return opU(d,vec2(p.y+2.2,0));
 }
 vec2 d=vec2(sdBox(p-vec3(3.2,0,0),vec3(.10,2.4,200)),0);
 d=opU(d,vec2(sdBox(p+vec3(3.2,0,0),vec3(.10,2.4,200)),0));
 d=opU(d,vec2(sdBox(p-vec3(0,2.4,0),vec3(3.2,.10,200)),0));
 d=opU(d,vec2(sdBox(p+vec3(0,2.4,0),vec3(3.2,.10,200)),0));
 vec3 q=p;
 float cell=floor((p.z+2.)/4.);
 q.z=mod(p.z+2.,4.)-2.;
 q.x+=D*.35*sin(cell*1.7+T*2.);
 q.y+=D*.25*cos(cell*1.3+T*1.7);
 q.xy=rot(D*.35*sin(cell+T*1.3))*q.xy;
 float frame=max(sdBox(q,vec3(2.85,2.05,.14)),-sdBox(q,vec3(2.55,1.75,.30)));
 d=opU(d,vec2(frame,1));
 d=opU(d,vec2(sdBox(q-vec3(0,1.82,-.16),vec3(2.30,.025,.03)),2));
 d=opU(d,vec2(sdBox(q-vec3(0,-1.82,-.16),vec3(2.30,.025,.03)),2));
 return d;
}
vec3 nrm(vec3 p,float e){
 vec3 n=vec3(0);
 for(int i=0;i<4;i++){
  vec3 o=vec3(abs(float(i&1)-float(i>>1&1))*2.-1.,float(i>>1&1)*2.-1.,float(i&1)*2.-1.);
  n+=o*map(p+o*e).x;
 }
 return normalize(n);
}
vec3 env(vec3 rd){
 vec3 c=mix(vec3(.006,.009,.016),vec3(.018,.028,.045),sat(rd.y*.5+.5));
 float r=pow(sat(dot(rd,normalize(vec3(-.6,.3,.4)))),32.);
 float c1=pow(sat(dot(rd,normalize(vec3(.6,-.2,.5)))),32.);
 c+=vec3(.35,.65,1.)*ss(28.,35.,B)*pow(sat(rd.z),6.)*2.;
 return c+vec3(1.,.025,.008)*r*4.+vec3(.008,.45,1.)*c1*4.;
}
vec3 shade(vec3 p,vec3 n,vec3 rd,float m){
 if(m>2.5){
  float edge=pow(1.-sat(dot(n,-rd)),3.);
  return vec3(.12,.14,.18)*(.2+.8*sat(dot(n,normalize(vec3(.4,.8,.3)))))+vec3(.8,.45,.12)*edge*.5;
 }
 if(m>1.5){
  float k=mod(floor(p.z/4.+.5),2.);
  return mix(vec3(4.,.035,.008),vec3(.008,.7,4.),k)*(1.-ss(8.,28.,HD));
 }
 float panel=(.5+.5*sin(p.z*.7854))*(1.-ss(10.,35.,HD));
 vec3 base=m<.5?vec3(.10,.12,.16):vec3(.20,.22,.26);
 float dif=.25+.75*sat(dot(n,normalize(vec3(.4,.8,.3))));
 float edge=pow(1.-sat(dot(n,-rd)),3.);
 return base*(dif*.18+panel*.03)+vec3(.08,.16,.24)*edge*.16;
}
vec3 vol(vec3 ro,vec3 rd,float len,float b){
 if(b>1.||len<.05)return vec3(0);
 float dt=min(len,10.)/32.;
 vec3 acc=vec3(0);
 for(int i=0;i<32;i++){
  vec3 p=ro+rd*((float(i)+J)*dt);
  float z=abs(fract(p.z/4.+.5)-.5)*4.;
  float shaft=exp(-z*1.5)*exp(-abs(p.x)*.7)*(.3+.7*sat(p.y+2.));
  float k=mod(floor(p.z/4.+.5),2.);
  vec3 lc=mix(vec3(1.,.025,.008),vec3(.008,.45,1.),k);
  float dust=.5+.5*sin(p.x*1.2+p.y+p.z*.7+T);
  acc+=(lc*shaft*(.85+.15*dust)*.025+vec3(.004,.006,.010))*dt;
 }
 return acc;
}
void cam(out vec3 ro,out vec3 tg,out float roll,out float zoom){
 float u=0.,seg=0.;
 roll=0.;zoom=1.35;
 if(S==0){
  u=B/4.;ro=vec3(.3*sin(u*3.),.2,-7.+5.*ss(0.,4.,B));tg=vec3(0);roll=.03*sin(u*4.);
 }else if(S==1){
  u=fract((B-4.)/2.);seg=floor((B-4.)/2.);
  ro=vec3((mod(seg,2.)*2.-1.)*1.2,.6*sin(seg*1.7),-4.+(B-4.)*3.2);
  tg=ro+vec3(-ro.x*.5,-ro.y*.4,5.);roll=.12*sin(seg*2.3)+.08*sin(u*3.1416);
 }else if(S==2){
  u=fract(B-12.);seg=floor(B-12.);
  ro=vec3(1.5*sin(seg*2.2),.8*cos(seg*1.4)-.6*u,-4.+(B-12.)*4.);
  tg=ro+vec3(-ro.x*.6,1.2,4.5);roll=.3*sin(seg*1.5)+.15*u;
 }else if(S==3){
  u=B-20.;ro=vec3(.9*sin(u*.8),.7*cos(u*.6),-4.+u*1.6);
  tg=ro+vec3(.8*sin(u*1.3),.4*cos(u),5.);roll=.25*sin(u*1.5)+.1*ss(24.,28.,B)*sin(u*4.);
 }else{
  u=B-28.;ro=vec3(0,0,-4.+u*(3.2+u*.35));tg=ro+vec3(0,0,6.);zoom=1.5+u*.08;
 }
}
void main(){
 T=abs(R.z);B=T/1.6;S=B<4.?0:B<12.?1:B<20.?2:B<28.?3:4;
 D=S==3?ss(20.,21.,B)*(1.-ss(27.,28.,B)):0.;
 J=.5;
 vec2 uv=(gl_FragCoord.xy-.5*R.xy)/R.y;
 vec3 ro,tg,rd,col=vec3(0),thr=vec3(1);
 float roll,zoom;
 cam(ro,tg,roll,zoom);
 vec3 f=normalize(tg-ro),rt=normalize(cross(f,vec3(sin(roll),cos(roll),0.))),up=cross(rt,f);
 rd=normalize(f*zoom+rt*uv.x+up*uv.y);
 for(int b=0;b<6;b++){
  BN=b;
  if(float(b)>=R.w)break;
  float tt=.02,d=0.,m=0.;
  vec3 p=ro;
  bool hit=false;
  for(int i=0;i<128;i++){
   p=ro+rd*tt;
   vec2 h=map(p);d=h.x;m=h.y;
   if(d<.0006+.00025*tt){hit=true;break;}
   tt+=max(d*.75,.012);
   if(tt>50.)break;
  }
  if(!hit){col+=thr*env(rd);thr=vec3(0);break;}
  HD=tt;
  vec3 n=nrm(p,.001+tt*.00015);
  col+=thr*vol(ro,rd,tt,float(b));
  col+=thr*shade(p,n,rd,m);
  if(m>1.5&&m<2.5){thr=vec3(0);break;}
  thr*=m>2.5?vec3(.82,.86,.92):m<.5?vec3(.72,.78,.86):vec3(.92,.95,1.);
  if(S==3)thr*=mix(vec3(1.),vec3(1.,.55,.45),D*.5*float(b&1));
  rd=reflect(rd,n);
  if(S==3)rd=normalize(rd+vec3(sin(T*3.+float(b)),cos(T*2.+float(b)),0.)*.015*D);
  ro=p+n*.004;
 }
 col+=thr*env(rd);
 O=vec4(col,1.);
}
