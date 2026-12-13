#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;

float S(float a,float b,float x){return smoothstep(a,b,x);}
float tp(vec2 p,float s,float r){
 vec2 u=p*vec2(s,-9.*s)+.5;
 return(abs(u.x-.5)>.48||abs(u.y-.5)>.48)?0.:textureLod(B,vec2(u.x,(u.y+r)*.25),0.).a;
}

void main(){
 vec2 uv=gl_FragCoord.xy/R.xy,p=uv-.5;
 float t=R.z,a=t*2.4,dr=(step(26.67,t)-step(53.33,t))+(step(73.33,t)-step(93.33,t)),pl=exp(-6.*mod(a,2.))*dr;
 uv-=p*pl*.014;
 vec2 ca=dot(p,p)*p*(.003+.01*pl);
 vec3 c=vec3(texture(A,uv+ca).r,texture(A,uv).g,texture(A,uv-ca).b);

 for(int i=2;i<8;i++){
  float l=float(i),w=exp2(l)/R.x*3.;
  for(int j=-2;j<=2;j++)c+=textureLod(A,uv+vec2(float(j)*w,0),l).rgb*(j==0?vec3(.05+.025*pl):vec3(.005,.007,.01));
 }

 c*=1.28-dot(p,p)*1.4;
 c=pow(max(1.-exp(-c*c*.84-c*.5),0.),vec3(.62));
 c+=vec3(1,.92,.78)*(.22*exp(-abs(t-6.67)*6.)+.28*exp(-abs(t-26.67)*8.))+vec3(.75,.92,1)*.55*exp(-abs(t-73.33)*9.);

 vec3 gl=vec3(1,.86,.56);
 c=mix(c,gl,tp(p-vec2(0,.28),1.15,1.)*(1.-S(1.1,2.2,abs(t-3.3)))+tp(p+vec2(0,.3),1.05,0.)*(1.-S(1.3,2.5,abs(t-9.9))));
 c=mix(c,vec3(.58,.88,1),tp(p+vec2(0,.33),1.9,3.)*(1.-S(1.6,2.6,abs(t-70.)))*(.65+.35*sin(t*15.)));

 float ec=S(99.8,102.2,t);
 c*=1.-ec*.55;
 c=mix(c,gl,ec*(tp(p-vec2(0,.032),1.-.028*(t-102.),0.)+tp(p+vec2(0,.085),1.95,2.)));
 if(ec>.01){
  vec2 s=vec2(1.78,1)*p-vec2(0,.178);float rs=length(s);
  c+=gl*ec*min(S(.004,.0015,rs-.004)+S(.0018,.0005,abs(rs-.016))+step(abs(s.y),.00085)*step(.034,abs(s.x))*step(abs(s.x),.28),1.);
 }

 c+=.02*(fract(53.*fract(dot(gl_FragCoord.xy,vec2(.067,.0058))+t))-.5);
 c*=S(0.,1.8,min(t,106.67-t))*step(abs(p.y),.422);
 O=vec4(c,1);
}
