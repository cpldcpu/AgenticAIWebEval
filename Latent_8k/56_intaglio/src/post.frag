#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float ss(float a,float b,float x){return smoothstep(a,b,x);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float TX(vec2 p,vec2 c,vec2 wh,float row){
 vec2 v=vec2((p.x-c.x)/wh.x+.5,.5-(p.y-c.y)/wh.y);
 if(max(abs(v.x-.5),abs(v.y-.5))>.5)return 0.;
 return textureLod(B,vec2(v.x,(v.y+row)/16.),.35).a;
}
void main(){
 float T=abs(R.z),b=T/1.875;
 vec2 uv=gl_FragCoord.xy/R.xy,pp=uv-.5;
 vec2 u=(gl_FragCoord.xy-.5*R.xy)/R.y;
 vec3 c=textureLod(A,uv,0.).rgb;
 // gentle print grade and grain
 float lu=dot(c,vec3(.3,.45,.25));
 c=mix(vec3(lu),c,1.1);
 c=mix(c,c*vec3(1.03,1.0,.95),ss(.3,.9,lu)*.6);
 c+=.018*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))+T))-.5);
 c*=1.-.12*dot(pp*vec2(1.,1.2),pp*vec2(1.,1.2));
 // ink colour for on-note lettering (copper before the press, dark after)
 float rollX=mix(-.82,.82,ss(32.7,35.9,b));
 float press=ss(rollX+.02,rollX-.02,u.x);
 vec3 inkc=mix(vec3(.40,.26,.15),vec3(.045,.095,.078),press);
 // note lettering rows 7..12
 float nt=0.;
 nt+=TX(u,vec2(0.,.246),vec2(.48,.030),7.)*ss(24.5,24.9,b);
 nt+=TX(u,vec2(-.375,.185),vec2(.96,.060),8.)*ss(25.2,25.6,b);
 nt+=TX(u,vec2(.375,.185),vec2(.96,.060),8.)*ss(25.2,25.6,b);
 nt+=TX(u,vec2(0.,-.208),vec2(.64,.040),9.)*ss(25.8,26.3,b);
 nt+=TX(u,vec2(0.,-.240),vec2(.416,.026),10.)*ss(26.2,26.7,b);
 nt+=TX(u,vec2(.375,.250),vec2(.48,.030),11.)*ss(26.6,27.1,b);
 nt+=TX(u,vec2(.375,-.188),vec2(.72,.045),12.)*ss(27.4,28.0,b);
 c=mix(c,inkc*0.95,clamp(nt,0.,1.)*.94);
 // SPECIMEN stamp text
 vec2 lq=rot(.20)*(u-vec2(0.,-.01));
 float st=TX(lq,vec2(.006,0.),vec2(.928,.058),13.)*ss(42.62,42.8,b);
 c=mix(c,vec3(.74,.13,.09),clamp(st,0.,1.)*.92);
 // captions in the lower margin, rows 0..6
 const float S0[7]=float[7](.5,8.3,16.3,24.3,32.3,40.3,44.7),
             E0[7]=float[7](5.6,13.4,21.4,29.4,37.4,43.4,47.9);
 for(int i=0;i<7;i++){
   float a=S0[i],e=E0[i],k=b-a,g=ss(0.,.55,k)*ss(0.,.55,e-b);
   if(g>.002){
     float tx=TX(vec2(pp.x,pp.y),vec2(0.,-.446),vec2(.73,.060),float(i));
     c=mix(c,vec3(.93,.85,.64),tx*g*.95);
   }
 }
 // fade up and down
 c*=ss(0.,1.2,b)*(1.-ss(47.3,48.15,b));
 O=vec4(c,1.);
}
