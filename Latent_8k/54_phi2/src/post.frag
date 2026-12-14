#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
// Overlapping bilinear footprints soften the square mip boundaries.
vec4 soft(vec2 p,float f){
 vec2 d=vec2(.55,-.55)*exp2(f)/vec2(textureSize(A,0));
 return .25*(textureLod(A,p+d,f)+textureLod(A,p-d,f)+textureLod(A,p+d.xx,f)+textureLod(A,p-d.xx,f));
}
void main(){
 float T=R.z,b=T/1.575+clamp((T-75.6)/1.5,0.,16.)/21.+clamp((T-150.)/1.5,0.,8.)/21.;
 vec2 uv=gl_FragCoord.xy/R.xy,p=uv-.5;
 float peak=exp(-abs(mod(b+4.,8.)-4.)*9.);
 // Suppress isolated hot pixels along grazing reflections.
 vec3 c=textureLod(A,uv,0.).rgb;
 vec2 d=1./vec2(textureSize(A,0));
 vec3 n=(textureLod(A,uv+d.xy*vec2(1,0),0.).rgb+textureLod(A,uv-d.xy*vec2(1,0),0.).rgb+
         textureLod(A,uv+d*vec2(0,1),0.).rgb+textureLod(A,uv-d*vec2(0,1),0.).rgb)*.25;
 c=mix(min(c,n*2.+.08),min(n,c*2.+.08),.24);
 float level=log2(float(textureSize(A,0).x)/1920.);
 for(int i=1;i<=8;i++){
   float f=float(i);
   c+=soft(uv+p*(.0007+peak*.003)*f*f,f+level).rgb*.076;
 }
 // Integrate an exponential line spread. The footprint grows with sample spacing.
 float streak=0.;
 for(float i=-24.;i<=24.;i++){
   float x=abs(i);
   vec2 q=uv+vec2(i*(.0016+.000155*x),0.);
   streak+=textureLod(A,q,level+log2(4.+.72*x)).a*exp(-x*x*.0056)*(1.-smoothstep(.475,.5,abs(q.x-.5)));
 }
 c+=streak*vec3(.018,.012,.009);
 for(float i=0.;i<4.;i++){
   vec2 q=p*(i*.61+.52);
   c+=soft(.5-q,5.45+level+i*.24).a*vec3(.026,.034,.052)*(1.-smoothstep(.32,.49,length(q)));
 }
 c=(c+vec3(1,.74,.56)*peak*.97)*(1.12-dot(p,p)*2.);
 c=pow(1.-exp(-max(c-.015,0.)),vec3(.64));
 c+=.009*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))+T))-.5);
 for(int i=0;i<4;i++){
   float k=b-vec4(2.4,6.,107.,110.)[i];
   vec2 v=(p+vec2(0,.327))*vec2(1.37,-15.)*(1.-.04*k)+.5;
   if(max(abs(v.x-.5),abs(v.y-.5))<.5)c=mix(c,vec3(1.,.88,.75),textureLod(B,(v+vec2(0,i))*vec2(1,.25),.4).a*clamp(1.82-abs(k),0.,1.));
 }
 c*=smoothstep(0.,1.55,min(b,112.-b))*step(abs(p.y),.431);
 O=vec4(c,1);
}