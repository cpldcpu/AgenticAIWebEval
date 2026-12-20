#version 300 es
precision highp float;
uniform vec4 R;
uniform highp sampler2D A,B;
out vec4 O;
void main(){
 vec2 u=gl_FragCoord.xy/R.xy,p=u-.5;
 float t=R.z;
 vec4 px=texture(A,u);
 vec3 c=px.rgb;
 if(px.a>.5){
  vec3 b=vec3(0);
  float w=0.;
  for(float j=0.;j<21.;j++){
   vec2 v=vec2(cos(j*2.4),sin(j*2.4))*sqrt(j)*px.a;
   vec4 m=textureLod(A,u+v/R.xy,1.4);
   float weight=smoothstep(.15,1.5,m.a);
   b+=m.rgb*weight;w+=weight;
  }
  c=b/max(.01,w);
 }
 for(float i=2.;i<10.;i++){
  vec2 v=.51*exp2(i)/R.xy;
  c+=.021*(textureLod(A,u+v,i)+textureLod(A,u-v,i)+textureLod(A,u+vec2(-v.x,v.y),i)+textureLod(A,u+vec2(v.x,-v.y),i)).rgb;
 }
 // Shaft visibility through the trunks, sampled back towards the moon.
 if(t>=17.5&&t<37.5){
  vec2 ray=vec2(.66+.19*sin(t*.4),1.17)-u;
  float tr=1.;
  vec3 fog=vec3(0);
  for(int j=0;j<28;j++){
   vec3 m=textureLod(A,u+ray*(float(j)+.5)*.021,1.3).rgb;
   tr*=.92+.08*smoothstep(.002,.047,m.g);
   fog+=tr*min(m,vec3(.072));
  }
  c+=fog*vec3(.029,.053,.085);
 }
 c*=1.24-1.6*dot(p,p);
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 c=pow(max(c,0.),vec3(.5));
 c=mix(c,c*c*(3.-2.*c),.25);
 c=mix(c,vec3(1,.93,.72),texture(B,.5+p*vec2(1.13,-1.27)).a*smoothstep(134.,136.,t));
 c+=.026*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))+t))-.5);
 O=vec4(c*smoothstep(0.,3.,min(t,140.-t))*step(abs(p.y),.439),1);
}
