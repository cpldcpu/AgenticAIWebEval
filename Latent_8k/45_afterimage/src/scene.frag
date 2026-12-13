#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float hash(vec2 p){return fract(sin(dot(p,vec2(13.13,71.7)))*4375.3);}
vec3 pal(float t){return .51+.49*cos(t+vec3(0,2,4));}
float textAt(vec2 p,float i){
 if(abs(p.x)>.5||abs(p.y)>.5)return 0.;
 return textureLod(B,vec2(.5+p.x,(i+.5-p.y)*.25),1.).a;
}
float rect(vec2 p,vec2 size){return max(abs(p.x)-size.x,abs(p.y)-size.y);}
float field(vec3 p,float t){
 p.xy=rot(t*.56)*p.xy;
 float h=4.;
 for(float i=0.;i<7.;i++){
  vec3 q=p-vec3(1.13*sin(t*.9+i*2.),.83*cos(t*1.14+i*2.7),.67*sin(t+i*4.));
  float d=length(q)-.42-.16*cos(i+t);
  h=min(d,h)-.125*pow(max(0.,1.-abs(h-d)*2.),2.);
 }
 return h;
}
// A corridor of braided scope traces and regularly spaced hoops
vec2 braid(vec3 v,float t){
 float z=v.z;
 v.xy-=.57*vec2(sin(z*.65+t),cos(z*.54+t));
 float a=atan(v.y,v.x)+z*.43+t;
 float r=length(v.xy);
 vec2 p=r*vec2(cos(mod(a+.3927,.7854)-.3927),sin(mod(a+.3927,.7854)-.3927));
 p.x-=1.48+.14*cos(z*2.7-t);
 p=rot(z*2.7+t)*p;
 float c=length(vec2(abs(p.x)-.16,p.y))-.081;
 float h=length(vec2(r-1.79,mod(z+.8,1.6)-.8))-.071;
 return vec2(min(c,h),h<c?1.:0.);
}
vec3 sky(vec3 d,float t){
 float y=abs(d.y);
 vec3 c=vec3(.02,.04,.11)+pal(t*.41+d.x*2.)*pow(1.-y,4.);
 c+=vec3(.23,.36,.64)*smoothstep(.72,.74,y);
 c+=vec3(2.,.7,.3)*step(.97,cos(14.*d.y+t));
 return c;
}
void main(){
 float t=R.z,b=t/.375,beat=exp(-fract(b)*5.),s=floor(t/12.);
 vec2 uv=gl_FragCoord.xy/R.xy,p=(uv-.5)*vec2(3.556,2.);
 bool atlas=t>=84.&&t<108.;
 if(atlas){
  s=uv.y<.5?(uv.x<.5?1.:2.):(uv.x<.5?4.:6.);
  p=(fract(uv*2.)-.5)*vec2(3.556,2.);
 }
 vec3 c=vec3(0),mint=vec3(.08,1,.6);
 float a=atan(p.y,p.x),r=length(p),x,y,z,h,l;
 vec2 q;
 if(s<2.){
  // scan a height field in strips from front to back
  float sweep=clamp(t*.29,0.,1.)*3.8-1.9;
  float build=smoothstep(2.6,10.,t);
  float old=-9.;
  for(float i=0.;i<82.;i++){
   z=1.+i*.24-fract(t*3.)*.24;
   x=p.x*z;
   y=.26+(-1.32+(.74*sin(x*1.4+z*.55)+.58*sin(x*.69-z*.68)+.34*cos(z*1.9+x))*
     smoothstep(.5,4.,abs(x)))/z;
   y=mix(0.,y,build);
   if(y>old&&p.y<y){
    float f=abs(fract(x*2.)-.5);
    l=min(abs(y-p.y),f/z*.5);
    c=mix(mint,vec3(.21,.32,1),smoothstep(10.,22.,t)*.72)*(.021+.003/(.002+l))*exp(-z*.068);
    break;
   }
   old=max(y,old);
  }
  if(p.y>old){
   q=p-vec2(0,.26-.25*smoothstep(10.,17.,t));
   h=length(q)-.46;
   if(h>0.){
    c+=mix(mint,vec3(1,.17,.33),smoothstep(9.,13.,t))*.018/(.033+h);
    c+=step(.997,hash(floor(p*210.)))*(.6+.4*sin(76.*a+t));
   }else c=mix(mint,vec3(1,.09,.26),smoothstep(9.,14.,t))*step(.23,fract(p.y*19.-t*.15))*.48;
   c*=build;
  }
  c+=mint*.003/(.002+abs(p.y))*exp(-build*13.);
  c*=step(p.x,sweep);
  c+=mint*.019/(.001+length(p-vec2(sweep,0)))*(1.-build);
  if(!atlas){
   c+=mint*textAt((p-vec2(0,.746))*vec2(.6,4.),1.)*smoothstep(4.,6.,t)*(1.-smoothstep(8.,11.,t));
   q=(p-vec2(0,.53))*vec2(.326,1.96);
   q.x+=.029*sin(112.*q.y+17.*t)*exp(-max(0.,t-12.)*3.);
   float ink=textAt(q,0.);
   float shade=textAt(q+vec2(.006,.069),0.);
   c=mix(c,vec3(.03,.07,.29),shade*smoothstep(12.,14.,t)*(1.-smoothstep(19.,22.,t)));
   c+=mix(vec3(.09,.57,.84),vec3(1.),smoothstep(-.1,.07,q.y))*ink*smoothstep(12.,14.,t)*(1.-smoothstep(19.,22.,t));
   // A party hall in silhouette, lit from the screens
   if(t>11.){
    float lift=1.-smoothstep(11.,16.,t);
    c+=vec3(.27,.19,.53)*smoothstep(11.,18.,t)*max(0.,1.-abs(p.y+.24)*2.);
    for(float i=0.;i<3.;i++){
     float u=1.8-i*.44;
     vec2 v=(p+vec2(.24*i,.31+i*.23+lift))*u;
     float id=floor(v.x+.5),n=hash(vec2(id,i));
     v.x-=id;
     v.y+=.076*sin(id+5.*t)*n-.13*n;
     vec3 phosphor=pal(n*8.+t*.42);
     vec3 dark=vec3(.026,.019,.068)*(2.1-i);
     if(v.y<-.17)c=dark;
     vec2 monitor=v-vec2(.22,-.044);
     c+=phosphor*.047/(.18+length(monitor))*smoothstep(-.74,-.08,-v.y);
     if(rect(monitor,vec2(.18,.15))<0.){
      c=dark;
      if(rect(monitor,vec2(.147,.106))<0.)c+=phosphor*(.37+.17*sin(monitor.y*125.+t*9.)+.36*beat);
     }
     vec2 head=v-vec2(-.21+.047*sin(t*4.19+id),.042+.025*sin(b*3.14+id));
     float shape=min(length(head*vec2(1.,.87))-.126,length((head+vec2(0,.27))*vec2(.83,1.))-.194);
     shape=min(shape,rect(head+vec2(0,.13),vec2(.071,.064)));
     if(shape<0.)c=dark+phosphor*.14*exp(shape*130.);
     if(n>.4&&abs(head.y)<.045&&abs(abs(head.x)-.13)<.024)c=dark+phosphor*.36;
    }
   }
   c*=1.-smoothstep(23.,24.,t);
  }
 }else if(s<4.){
  for(float i=0.;i<4.;i++){
   z=fract(t*.35+i*.25);
   q=p*(88.-77.*z);
   c+=pal(i+t*.24)*step(.985,hash(floor(q)))*max(0.,1.-length(fract(q)-.5)*7.)*z;
  }
  if(s==3.){
   for(float i=0.;i<5.;i++){
    float m=t+i*.031;
    h=abs(r-1.23-.13*sin(a*7.+m*3.)-.15*cos(3.*a-m*4.));
    c+=pal(a*3.+t+i*.13)*.0018/(.006+h);
   }
  }
 }else if(s<5.){
  q=rot(.29*sin(t))*p;
  for(float i=0.;i<13.;i++){
   y=q.y-.69*sin(t+i*.43+q.x*.82)-.23*sin(q.x*2.-t);
   if(abs(y)<.071)c=pal(t*.6+i*.34)*(.049+pow(.5+.5*cos(y*46.+1.),8.)*.61);
  }
  c+=mint*textAt(p*vec2(.56,3.),2.)*.32;
 }else if(s<6.||atlas){
  vec3 o=vec3(0,0,-4),d=normalize(vec3(p,2.7));
  z=0.;
  float halo=1.;
  for(int i=0;i<58;i++){
   h=field(o+d*z,t);
   halo=min(halo,h);
   z+=h;
   if(h<.002||z>9.)break;
  }
  c=sky(d,t)*.09;
  if(h<.002){
   vec3 v=o+d*z,e=vec3(.002,0,0);
   vec3 n=normalize(vec3(field(v+e.xyy,t),field(v+e.yxy,t),field(v+e.yyx,t))-h);
   vec3 mirror=reflect(d,n);
   c=sky(mirror,t)*.78+pal(t)*pow(max(0.,1.+dot(n,d)),3.);
   c+=vec3(.6,.95,1)*textAt(mirror.xy*vec2(.61,3.8),0.)*step(0.,mirror.z);
  }else c+=pal(t)*.011/(.02+halo);
 }else if(s==6.){
  float travel=(t-72.)*3.2;
  vec3 o=vec3(.57*sin(travel*.65+t),.57*cos(travel*.54+t),travel);
  vec3 d=normalize(vec3(rot(.42*t)*p,1.17));
  d.xy+=vec2(.21*cos(travel*.65+t),-.21*sin(travel*.54+t));
  vec3 v=o;
  z=0.;
  float shine=0.;
  for(int i=0;i<88;i++){
   v=o+d*z;
   q=braid(v,t);
   shine+=.004/(.019+abs(q.x));
   if(q.x<.002||z>19.)break;
   z+=q.x*.51;
  }
  vec3 hue=pal(v.z*.47-t*.66+q.y*2.);
  if(q.x<.002){
   vec3 e=vec3(.002,0,0);
   vec3 n=normalize(vec3(braid(v+e.xyy,t).x,braid(v+e.yxy,t).x,braid(v+e.yyx,t).x)-q.x);
   c=hue*(.23+1.9*step(.91,sin((v.z-travel)*2.1-t*6.)))+sky(reflect(d,n),t)*.64;
  }
  c=c*.72*exp(-.13*z)+hue*shine*.047;
  c+=vec3(.16,.41,1)*.056/(.02+length(p));
 }else{
  c=mint*textAt(p*vec2(.33,2.),0.);
  if(t>114.75)c=vec3(.46,.79,1)*textAt((p-vec2(-.88,.62))*vec2(.77,4.4),3.)+.112*hash(gl_FragCoord.xy+floor(t*25.));
  if(t<=114.75)c+=textAt((p+vec2(0,.39))*vec2(.8,5.),2.);
 }
 if(R.w>0.&&R.w<.2&&!atlas&&t<108.){
  float k=R.w;
  q=rot(k*(s==4.?1.:.09))*p*exp(-k*(s==4.?1.7:.29));
  vec3 prev=textureLod(A,.5+q/vec2(3.556,2.),0.).rgb;
  if(s==4.)prev=mix(prev,prev.brg,.018);
  c=max(c,min(prev,vec3(2.))*exp(-k*(s==4.?5.:s<2.?22.:s<4.?26.:s==6.?68.:21.)));
 }
 O=vec4(c,1);
}
