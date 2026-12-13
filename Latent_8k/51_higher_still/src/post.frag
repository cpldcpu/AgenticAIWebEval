#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float text(vec2 p,float scale,float row){
 vec2 v=p*scale*vec2(1,-9)+.5;
 return abs(v.x-.5)<.5&&abs(v.y-.5)<.5?textureLod(B,(v+vec2(0,row))*vec2(1,.25),0.).a:0.;
}
void main(){
 vec2 uv=gl_FragCoord.xy/R.xy,p=uv-.5;
 float t=R.z;
 // Use transmittance to suppress march noise in cloud interiors.
 vec4 sampleA=texture(A,uv);
 vec3 c=mix(sampleA.rgb,textureLod(A,uv,1.14).rgb,.78-.64*sampleA.a);
 for(int i=2;i<9;i++)c+=textureLod(A,uv,float(i)).rgb*.032;
 c*=.81-dot(p,p)*.84;
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 c=pow(max(c,0.),vec3(.513));
 c=mix(c,c*c*(3.-2.*c),.21);
 // Bright out-of-focus ice crystals close to the camera
 if(t>72.&&t<90.){
  for(int i=1;i<5;i++){
   float w=float(i);
   vec2 v=p*vec2(1.78,1)*w*7.+t*vec2(-.37,.35)+w*8.;
   float h=fract(sin(dot(floor(v),vec2(47.7,85.3)))*367.);
   float d=length(fract(v)-.5+.34*cos(vec2(h*14.+t,h*51.)));
   c+=step(.86,h)*pow(max(0.,sin(h*341.+t*3.)),8.)*.68*(1.-smoothstep(.007,.048,d));
  }
 }
 float last=smoothstep(113.,116.,t);
 float v=text(p+vec2(0,.14),1.21-.024*t,0.)*(1.-smoothstep(1.2,2.8,abs(t-3.)));
 v+=text(p+vec2(0,.29),1.6,1.)*(1.-smoothstep(.8,2.6,abs(t-9.)));
 v+=last*(text(p-vec2(0,.035),1.,0.)+text(p+vec2(0,.082),1.5,2.)+text(p+vec2(0,.31),1.5,3.));
 c=mix(c*(1.-.48*last),vec3(1,.95,.87),v);
 c+=.014*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))+t))-.5);
 c*=smoothstep(0.,2.,min(t,120.-t))*step(abs(p.y),.46);
 O=vec4(c,1);
}
