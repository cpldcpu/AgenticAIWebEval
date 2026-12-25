#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float hash(vec2 p){return fract(sin(dot(p,vec2(12.99,78.23)))*4375.5);}
void main(){
 vec2 u=gl_FragCoord.xy/R.xy,q=(u-.5)*vec2(R.x/R.y,1),p,i;
 float t=R.z,s=floor(t/8.),v=fract(t/8.)*8.,k,h,d=texture(A,u).a,w=0.,b;
 vec3 c=vec3(0);
 // lens: gather over the circle of confusion
 float o=s<2.||s>11.?.3:s<8.?1.1:.35;
 k=clamp(abs(1.-1./max(d,.2))*o,0.,1.)*.022;
 h=hash(gl_FragCoord.xy+t)*6.28;
 for(int n=0;n<72;n++){
  float f=float(n)+.5,r=sqrt(f/72.)*max(k,.009*o);
  p=r*vec2(cos(f*2.4+h),sin(f*2.4+h));
  vec4 a=texture(A,u+p*vec2(R.y/R.x,1));
  b=clamp(abs(1.-1./max(a.a,.2))*o,0.,1.)*.022;
  b=smoothstep(r-.0012,r+.0004,a.a>d?min(b,k):b)+.0001;
  c+=a.rgb*b;w+=b;
 }
 c/=w;
 // bloom from the small mips
 for(int n=4;n<8;n++)c+=.035*textureLod(A,u,float(n)).rgb;
 // dust on the pane, lit by the lamps
 float lit=dot(textureLod(A,vec2(.5,.8),7.).rgb,vec3(.4));
 for(int n=1;n<4;n++){
  p=q*float(n)*26.+float(n)*7.+vec2(s*3.7,0);i=floor(p);b=hash(i);
  c+=vec3(1.,.85,.65)*smoothstep(.12*b,.0,length(p-i-.5+.3*vec2(cos(b*99.),sin(b*77.))))*step(.72,b)*(.03+lit*.5);
 }
 // the street mirrored in the pane
 h=s<1.?1.:s>12.?smoothstep(2.,4.,v):s<2.||s==8.?.35:.1;
 for(int n=0;n<9;n++){
  float f=float(n);
  p=q-vec2(fract(hash(vec2(f,3))+t*(.012+.03*step(6.,f))*(mod(f,2.)*2.-1.))*2.6-1.3,-.12+.25*hash(vec2(f,7))-.1*step(6.,f));
  c+=h*.3*mix(vec3(1.,.5,.2),mod(f,3.)<1.?vec3(1.,.06,.04):vec3(.35,.55,1.),hash(vec2(f,9)))*smoothstep(.05,.044,length(p))*(.7+.3*smoothstep(.03,.045,length(p)));
 }
 c*=1.15-.9*dot(q,q)*.6;
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 c=pow(max(c,0.),vec3(.4545));
 c+=vec3(.95,.8,.55)*textureLod(B,vec2(u.x,1.-u.y),0.).a*(smoothstep(1.,2.5,t)*smoothstep(7.6,6.4,t)+smoothstep(108.,109.5,t))*.85;
 c+=(hash(gl_FragCoord.xy+t*.7)-.5)*.022;
 O=vec4(c*smoothstep(0.,1.,t)*smoothstep(112.,110.8,t),1);
}
