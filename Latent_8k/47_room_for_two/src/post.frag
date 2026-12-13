#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
void main(){
 float t=R.z,s=floor(t/12.8),u=fract(t/12.8);
 vec2 uv=gl_FragCoord.xy/R.xy,p=(uv-.5)*vec2(3.556,2.);
 float kick=exp(-fract(t/.4)*6.);
 float transition=exp(-u*37.)*step(1.,s);
 vec2 center=uv-.5;
 uv-=center*transition*.29;
 if(s==2.||s==3.||s==6.)uv-=center*kick*.036;
 float fail=s==4.?smoothstep(.48,.62,u)*(1.-smoothstep(.78,.97,u)):0.;
 float fault=fail*smoothstep(-.16,.11,p.x);
 float seed=fract(sin(floor(p.y*47.)+floor(t*19.)*13.)*4912.);
 float cell=1.+floor(25.*fault*seed);
 uv=mix(uv,(floor(uv*R.xy/cell)+.5)*cell/R.xy,fault);
 uv.x+=fault*.13*(seed-.5)*step(.61,seed);
 vec2 offset=vec2(.007*transition+.0008+fault*.021,0);
 vec3 c=vec3(texture(A,uv+offset).r,texture(A,uv).g,texture(A,uv-offset).b);
 if(s==2.||s==3.||s==6.){
  for(float i=0.;i<12.;i++){
   c+=textureLod(A,uv-center*i*.011,1.).rgb*.047*smoothstep(.38,1.34,length(p));
  }
 }
 c+=fault*vec3(.7,.13,.06)*step(.92,seed);
 if(s==8.){
  float age=max(t-110.,0.);
  vec2 q=p-vec2(0,.43);
  c+=vec3(1,.27,.11)*sin(min(1.,age*3.)*1.57)*exp(-age*3.)*.063/(.038+abs(length(q)-age*1.8));
 }
 c+=vec3(.26,.17,.1)*transition;
 for(float i=2.;i<8.;i++)c+=textureLod(A,uv,i).rgb*.09;
 c*=1.-.14*dot(p,p);
 c+=.014*fract(sin(dot(gl_FragCoord.xy,vec2(37.13,41.73)))*4731.);
 if(s==1.){
  float shine=abs(p.x+.21*p.y+1.81-3.62*u);
  c+=vec3(.29,.089,.034)*exp(-17.*shine);
 }
 c=pow(1.-exp(-max(c,0.)*1.41),vec3(.69));
 for(int i=0;i<8;i++){
  float start=float[8](1.,13.,58.,64.,70.,91.,104.,110.)[i];
  float len=float[8](10.,9.,5.,5.,5.,9.,6.,5.)[i];
  float h=t-start;
  if(h<0.||h>len)continue;
  vec2 q=(p-vec2(0,i==1?.66:i==5?.68:i>=6?-.839:i==3||i==4?-.825:-.73))*vec2(i==1?.35:.54,i==1?2.45:4.7);
  float alpha=smoothstep(0.,.44,min(h,len-h));
  // 11 by 9 Clawd sender icon from Extended Thinking (02), top row first.
  if(i==0||i==5){
   ivec2 v=ivec2(floor(vec2(q.x+(i==0?.64:.455),-q.y*.115)*54.+vec2(5.5,4.5)));
   if(v.x>=0&&v.x<11&&v.y>=0&&v.y<9&&((int[9](1022,1022,abs(sin(t*1.6))<.108?2047:1787,2047,1022,1022,650,650,650)[v.y]>>v.x)&1)>0)c=mix(c,vec3(1,.48,.29),alpha);
  }
  if(abs(q.x)<.5&&abs(q.y)<.48){
   float m=textureLod(B,vec2(q.x+.5,(float(i)+.5-q.y)/16.),.5).a;
   if(i==0){
    float cursor=.03226*floor(h*7.);
    m=m*step(q.x+.5,cursor)+step(abs(q.x+.5-cursor),.015)*step(abs(q.y),.26);
   }
   float shadow=textureLod(B,vec2(q.x+.502,(float(i)+.46-q.y)/16.),3.).a;
   c*=1.-.93*shadow*alpha*(i==0?step(q.x+.5,.03226*floor(h*7.)):1.);
   c=mix(c,i==2?vec3(1,.27,.12):vec3(1,.95,.8),m*alpha);
  }
 }
 O=vec4(c*smoothstep(0.,.77,min(t,115.2-t)),1);
}
