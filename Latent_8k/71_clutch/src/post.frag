#version 300 es
precision highp float;
uniform sampler2D A,B;
uniform vec4 R[128];
out vec4 O;
void main(){
 vec2 z=R[121].yz,u=gl_FragCoord.xy/z,v;
 float f=length(R[123].xyz-R[122].xyz),n=fract(sin(dot(u,vec2(12.9,78.2))+R[121].x)*43758.5),a=n*6.28,w=1.,
 c=texture(A,u).w;
 c=min(abs(1.-f/c)*R[121].w,.018);
 vec3 o=textureLod(A,u,0.).xyz;
 // depth of field: a golden-angle disc
 for(float i=1.;i<40.;i++){
  a+=2.4;
  v=u+vec2(cos(a)*z.y/z.x,sin(a))*c*sqrt(i/40.);
  vec4 s=textureLod(A,v,c*90.);
  float k=s.w>texture(A,u).w-.5?1.:smoothstep(0.,c,min(abs(1.-f/s.w)*R[121].w,.018)+.0005);
  o+=min(s.xyz,6.)*k;w+=k;
 }
 o/=w;
 for(float i=2.;i<8.;i++)o+=textureLod(A,u+(n-.5)*.004,i).xyz*.018;
 o=max(o+R[120].w,0.);
 // title and words
 vec4 t=texture(B,vec2(u.x,1.-u.y));
 o=mix(o,t.xyz*t.xyz*(.8+R[120].x),t.w);
 v=u-.5;
 o*=1.-dot(v,v)*.8;
 o=o*(2.51*o+.03)/(o*(2.43*o+.59)+.14);
 O=vec4(pow(o,vec3(.4545))+(n-.5)*.02,1);
}
