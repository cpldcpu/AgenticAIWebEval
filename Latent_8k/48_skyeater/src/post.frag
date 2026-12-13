#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float type(vec2 p,float s,float row){
 vec2 u=p*vec2(s,-9.*s)+.5;
 if(abs(u.y-.5)>.49||abs(u.x-.5)>.49)return 0.;
 return textureLod(B,(u+vec2(0,row))*vec2(1,.25),0.).a;
}
void main(){
 vec2 uv=gl_FragCoord.xy/R.xy,p=uv-.5;
 float t=R.z,a=t*2.5;
 float drop=step(25.6,t)-step(51.2,t)+step(64.,t)-step(89.6,t);
 float pulse=exp(-6.*mod(a,2.))*drop;
 uv-=p*pulse*.017;
 vec2 prism=dot(p,p)*p*(.003+.012*pulse);
 vec3 c=vec3(texture(A,uv+prism).r,texture(A,uv).g,texture(A,uv-prism).b);
 // Petal-shaped sparks flying by the lens
 for(int i=0;i<9;i++){
  float f=float(i),d=fract(f*.618-t*(.25+.12*drop));
  vec2 q=p*vec2(1.78,1)*d*5.;
  q+=vec2(f*23.,f*18.-t*.32);
  vec2 cell=floor(q),r=fract(q)-.5;
  float h=fract(sin(dot(cell,vec2(17,91)))*1253.);
  r+=.32*cos(vec2(h*321.,h*713.+t));
  float m=dot(r,vec2(cos(h*98.+t),sin(h*98.+t)));
  float l=sqrt(dot(r,r)+m*m*6.);
  c+=mix(vec3(1,.058,.011),vec3(1,.65,.13),h)*(1.-smoothstep(.013,.014+.054*(1.-d),l))*step(.6,h)*d*(1.-d)*5.;
 }
 // Bloom and a short zoom accent on the downbeat
 for(int i=2;i<9;i++){
  float f=float(i);
  c+=textureLod(A,uv,f).rgb*.049;
  c+=texture(A,uv-p*f*.012).rgb*.044*pulse;
 }
 c*=vec3(1.02,.998,1.04)*(1.32-dot(p,p)*1.6);
 c=pow(1.-exp(-c*c*.94-c*.45),vec3(.61));
 c+=.34*exp(-abs(t-25.6)*8.)+exp(-abs(t-64.)*4.)+.24*exp(-abs(t-20.8)*6.);
 vec3 ink=vec3(1,.844,.52);
 float title=smoothstep(89.6,92.,t);
 c=mix(c,vec3(.023,.011,.036),title);
 // The last sparks drift behind the lettering
 if(t>89.6){
  for(int i=0;i<6;i++){
   float j=float(i);
   float age=max(0.,t-89.6-.8*j);
   vec2 r=p*vec2(1.78,1)-vec2(.62*sin(j*3.65+1.),.24*cos(j*2.7)) + vec2(0,.045*age*age);
   float w=atan(r.x,r.y)*11.;
   float k=floor(w);
   float rad=length(r);
   float speed=.22+.09*sin(k*67.);
   float d=abs(rad-speed*log(1.+age*2.));
   c+=2.6*mix(ink,vec3(1,.14,.08),.5+.5*cos(k*8.))*exp(-d*98.-age*1.4-abs(fract(w)-.5)*rad*91.)*smoothstep(0.,.04,age);
  }
 }
 c=mix(c,ink,type(p,1.,1.)*(1.-smoothstep(1.,3.,abs(t-3.2))));
 c=mix(c,ink,title*(type(p-vec2(0,.034),1.-.037*(t-92.),0.)+type(p+vec2(0,.082),2.04,2.)));
 // A gilt seal
 vec2 s=vec2(1.778,1)*p-vec2(0,.176);
 float d=abs(s.x)+abs(s.y);
 c+=ink*title*(1.-smoothstep(.001,.002,min(abs(d-.017),abs(d-.009))));
 c+=ink*title*step(abs(s.y),.00087)*step(.03,abs(s.x))*step(abs(s.x),.29);
 c+=.024*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))+t))-.5);
 c*=smoothstep(0.,2.,min(t,96.-t))*step(abs(p.y),.42);
 O=vec4(c,1);
}
