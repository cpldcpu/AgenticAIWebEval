#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
// one row of the text canvas, s = scale
float tx(vec2 p,float s,float r){
 p=p*vec2(s,-9.*s)+.5;
 return abs(p.x-.5)<.5&&abs(p.y-.5)<.5?textureLod(B,vec2(p.x,(p.y+r)/4.),0.).a:0.;
}
void main(){
 vec2 uv=gl_FragCoord.xy/R.xy,p=uv-.5;
 float t=R.z;
 vec3 c=texture(A,uv).rgb;
 for(int i=1;i<8;i++)c+=textureLod(A,uv,float(i)).rgb*.03;
 c*=(.55-dot(p,p)*.35)/pow(dot(textureLod(A,vec2(.5),9.).rgb,vec3(.33))+.1,.5);
 c+=2.*exp(-abs(t-60.)*3.);
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 c=pow(max(c,0.),vec3(.45));
 c=mix(c,c*c*(3.-2.*c),.5);
 c=mix(c,vec3(1),clamp(tx(p-vec2(0,.3),1.6,1.)*min(t-.5,4.5-t)
  +tx(p+vec2(0,.36),1.,0.)*min(t-5.5,9.5-t)
  +(tx(p-vec2(0,.05),1.,0.)+tx(p+vec2(0,.06),1.6,2.)+tx(p+vec2(0,.3),1.5,3.))*min(t-91.,98.-t),0.,1.));
 c+=(fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))-.5)/255.;
 O=vec4(c*clamp(min(t,99.5-t),0.,1.),1);
}
