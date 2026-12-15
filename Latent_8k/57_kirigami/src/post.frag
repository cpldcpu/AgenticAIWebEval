#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f*=f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float TX(vec2 p,vec2 c,vec2 wh,float row){
 vec2 v=vec2((p.x-c.x)/wh.x+.5,.5-(p.y-c.y)/wh.y);
 if(max(abs(v.x-.5),abs(v.y-.5))>.5)return 0.;
 return textureLod(B,vec2(v.x,(v.y+row)/8.),.35).a;
}
void main(){
 float T=abs(R.z),b=T/1.8;
 vec2 uv=gl_FragCoord.xy/R.xy,pp=uv-.5;
 vec3 c=textureLod(A,uv,0.).rgb;
 // paper grain and soft vignette
 c*=.965+.07*vn(pp*vec2(560.,420.));
 c*=1.-.16*dot(pp,pp)*1.3;
 c+=.012*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))+T))-.5);
 // caption paper tags, rows 0..6
 const float S0[7]=float[7](.5,8.25,16.25,24.25,32.25,40.25,44.6),
             E0[7]=float[7](5.2,13.2,21.2,29.2,37.2,44.0,47.9);
 for(int i=0;i<7;i++){
   float a=S0[i],e=E0[i],k=b-a,g=ss(0.,.55,k)*ss(0.,.55,e-b);
   if(g>.002){
     float fi=float(i);
     vec2 tc=vec2(0.,-.436);
     vec2 q=rot(fi==0.?-.025:.014*sin(fi*7.))*(pp-tc);
     // paper tag with tiny scalloped bite at the top edge
     vec2 bq=abs(q)-vec2(.295,.042);
     float sd=max(bq.x,bq.y);
     float a1=ss(.0025,-.0025,sd);
     float sh=ss(.006,-.004,sd);
     c*=1.-.35*sh*(1.-a1)*g;
     vec3 tag=vec3(.965,.92,.82)*(.9+.14*vn(q*120.+fi))+.02*vn(q*500.);
     tag*=1.-.12*ss(0.,.02,bq.x)*ss(0.,-.01,bq.y);
     c=mix(c,tag,a1*g);
     // punched hole
     float hd=length(q-vec2(-.262,0.));
     c=mix(c,vec3(.10,.12,.14),ss(.010,.007,hd)*a1*g);
     // ink text
     float tx=TX(pp,tc,vec2(.76,.058),fi);
     c=mix(c,vec3(.10,.12,.15),tx*a1*g*.96);
   }
 }
 // fade up from ink and out to ink
 vec3 inkf=vec3(.055,.085,.115);
 c=mix(inkf,c,ss(0.,1.1,b));
 c=mix(c,inkf,ss(47.3,48.0,b));
 O=vec4(c,1.);
}
