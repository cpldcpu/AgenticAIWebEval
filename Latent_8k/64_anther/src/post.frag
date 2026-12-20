#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
void main(){
 vec2 uv=gl_FragCoord.xy/R.xy,p=uv-.5;
 float t=R.z*1.125;
 vec4 a=texture(A,uv);
 float focus=t<16.?2.55-.77*t/16.:t<32.?1.55+.82*(t-16.)/16.:t<48.?4.:t<64.?1.08:t<80.?2.+.375*(t-64.):2.2+(t-80.)/16.;
 if(t>=32.&&t<48.||t>=80.)focus=a.a;
 vec3 c=textureLod(A,uv,clamp(4.*abs(1.-focus/max(a.a,.1))-.45,.45,3.4)).rgb;
 for(float i=2.;i<9.;i+=1.)c+=.063*textureLod(A,uv,i).rgb;
 // Drifting pollen with a brief updraft as the circuit closes
 for(float i=0.;i<4.;i++){
  vec2 q=p*vec2(1.78,1.)*(7.+i*2.)+i*14.;
  q.y-=t*(.18+i*.06)+smoothstep(60.,70.,t)*6.;
  q.x+=sin(q.y*.53+t*.54+i)*.37-t*.24;
  float h=fract(52.982*fract(dot(floor(q),vec2(.06711056,.00583715))));
  float d=length(fract(q)-.5-.36*sin(vec2(38.,65.)*h));
  c+=vec3(1.,.72,.24)*(.3+.7*sin(h*400.+t)*sin(h*400.+t))*smoothstep(.76,1.,h)*exp(-d*(23.+i*10.))*(.26+smoothstep(52.,68.,t)*1.3);
 }
 // Pollen gathers in two helical streams before dispersing over the hills.
 if(t>66.){
  vec2 q=p*vec2(1.78,1.);
  for(float k=0.;k<10.;k++){
   float h=fract(k*.618);
   float phase=q.y*6.-t*.61+k*3.14159+h*.65;
   float x=(.29+.17*h)*sin(phase)+.12*sin(q.y*5.+t*.4);
   float z=cos(phase);
   vec2 cell=vec2((q.x-x)*20.,(q.y-.17*t)*(28.+h*17.))+k*11.;
   float seed=fract(sin(dot(floor(cell),vec2(36.,63.)))*4375.);
   float d=length(fract(cell)-.5+.34*sin(seed*vec2(40.,14.)));
   float w=exp(-abs(cell.x-k*11.)*.63)*(.55+.45*z);
   c+=mix(vec3(1.,.51,.1),vec3(.29,.64,1.),smoothstep(75.,82.,t))*w*(exp(-d*5.)*seed*.94+.008)*smoothstep(69.,77.,t)*(1.-smoothstep(81.,87.,t));
  }
 }
 c*=1.04*max(0.,1.-2.52*dot(p,p));
 c=pow(1.-exp(-c),vec3(.53));
 float j=t<16.?0.:t<89.?1.:2.;
 vec2 v=vec2(.5+p.x*.9,.0625+j*.125-(p.y+(t<16.?.29:0.))*.98);
 c*=1.-.78*smoothstep(82.,88.,t);
 c+=vec3(1.,.87,.67)*texture(B,v).r*step(abs(v.y-.0625-j*.125),.062)*smoothstep(0.,2.,t-2.)*(1.-smoothstep(8.,11.,t)+smoothstep(84.,88.,t)*(1.-smoothstep(88.,89.,t)+smoothstep(89.,90.,t)));
 c+=.015*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5);
 O=vec4(c*smoothstep(0.,3.,t)*(1.-smoothstep(92.,96.,t)),1);
}
