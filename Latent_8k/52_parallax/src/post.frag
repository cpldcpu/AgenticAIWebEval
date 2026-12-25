#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
void main(){
 vec2 uv=gl_FragCoord.xy/R.xy,p=uv-.5;
 float b=R.z*13./24.;
 vec3 c=texture(A,uv).rgb;
 for(int i=1;i<10;i++){
  float f=float(i);
  c+=textureLod(A,uv+p*.001*f*f,f).rgb*.067;
 }
 float flash=max(exp(-abs(b-40.)*4.),.64*exp(-abs(b-16.)*9.));
 if(b>44.&&b<92.)flash+=.24*exp(-11.*abs(mod(b+4.,8.)-4.));
 c+=flash*vec3(3,2.1,1.3);
 c*=1.13-dot(p,p)*2.;
 c=pow(1.-exp(-max(c-.001,0.)),vec3(.62));
 c*=vec3(.95,1.,1.06);
 c*=1.-.085*exp(-fract(b*4.)*6.)*(1.-smoothstep(38.,40.,b));
 // Ephemeris plate
 float scan=max(1.-smoothstep(1.,4.,abs(b-59.)),1.-smoothstep(2.,6.,abs(b-9.)));
 vec2 q=abs(fract((p+vec2(b*.003,0))*vec2(32,18))-.5);
 c+=vec3(.09,.8,1)*scan*.097*step(.48,max(q.x,q.y));
 vec2 m=p*vec2(1.778,1);
 float a=atan(m.y,m.x);
 float h=length(m);
 float tick=step(.8,cos(a*120.))*step(.245,h)*step(h,.256);
 float arc=abs(fract(h*4.+b*.043)-.5);
 c+=vec3(.11,.83,1)*scan*(.31*tick+.21*step(arc,.003));
 vec2 ruler=abs(p);
 float u=fract((ruler.x+.025*b)*32.);
 c+=vec3(.24,.83,1)*scan*.45*
   step(.324,ruler.y)*step(ruler.y,.342+.017*step(u,.08))*
   step(fract(u*5.),.17);
 c=mix(c,c.bgr*vec3(.45,.85,1.22),scan*.74);
 // A fleeting photographic echo as the angle changes
 if(b>45.&&b<93.){
  float w=mod(b,8.);
  c+=exp(-w*4.)*.52*textureLod(A,.5+p*(.93-w*.53),2.).rgb;
 }
 for(int i=0;i<4;i++){
  float x=float(i);
  float k=b-vec4(8,24,46,94)[i];
  float fade=1.-smoothstep(1.,4.,abs(k));
  c*=1.-.42*fade*exp(-abs(p.y)*36.);
  vec2 v=p*vec2(1.,-16.)*vec4(1.02,1.06,1.17,1.39)[i]*(1.-.061*k)+.5;
  if(max(abs(v.x-.5),abs(v.y-.5))<.5)c=mix(c,vec3(1),textureLod(B,(v+vec2(0,x))*vec2(1,.25),.48).a*fade);
 }
 c+=.026*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))+b))-.5);
 c*=smoothstep(0.,3.,min(b,100.-b))*step(abs(p.y),.39);
 O=vec4(c,1);
}