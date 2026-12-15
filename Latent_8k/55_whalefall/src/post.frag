#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float ss(float a,float b,float x){return smoothstep(a,b,x);}
vec4 soft(vec2 p,float f){vec2 d=vec2(.55,-.55)*exp2(f)/vec2(textureSize(A,0));return .25*(textureLod(A,p+d,f)+textureLod(A,p-d,f)+textureLod(A,p+d.xx,f)+textureLod(A,p-d.xx,f));}
void main(){
 float T=abs(R.z),b=T/4.;
 vec2 uv=gl_FragCoord.xy/R.xy,p=uv-.5;
 // Suppress isolated hot pixels along grazing edges.
 vec3 c=textureLod(A,uv,0.).rgb;
 vec2 d=1./vec2(textureSize(A,0));
 vec3 n=(textureLod(A,uv+d.xy*vec2(1,0),0.).rgb+textureLod(A,uv-d.xy*vec2(1,0),0.).rgb+
         textureLod(A,uv+d*vec2(0,1),0.).rgb+textureLod(A,uv-d*vec2(0,1),0.).rgb)*.25;
 c=mix(min(c,n*2.+.08),min(n,c*2.+.08),.24);
 // Teal mist: wide overlapping taps peel bright shafts and bones into the water.
 float level=log2(float(textureSize(A,0).x)/1920.);
 for(int i=1;i<=8;i++){
   float f=float(i);
   c+=soft(uv+p*(.0008+.0012*b/36.)*f*f,f+level).rgb*.013*vec3(.72,.94,1.);
 }
 float e2=dot(p,p);
 c=(c+vec3(.004,.009,.012))*(1.1-e2*1.9);
 // Impact flash at bar 15 and its afterglow.
 float fl=ss(14.94,15.03,b)*exp(-max(b-15.,0.)*7.)*.4;
 c+=vec3(.55,.62,.62)*fl;
 // Tone curve, split-tone grade and fine grain.
 c=pow(1.-exp(-max(c-.004,0.)*1.08),vec3(.64));
 float lu=dot(c,vec3(.3,.45,.25));
 c=mix(c,c*vec3(1.1,1.0,.86),smoothstep(.35,.95,lu)*.75);
 c=mix(vec3(lu),c,1.16);
 c+=.022*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))+T))-.5);
 // Caption windows: start bar, end bar, vertical centre; row i of the texture
 const float S0[6]=float[6](6.3,12.4,18.4,24.3,30.35,32.9),
             E0[6]=float[6](9.25,14.3,20.7,26.15,32.,36.6),
             Y0[6]=float[6](-.265,-.3,-.3,-.3,-.3,-.278);
 for(int i=0;i<6;i++){
   float a=S0[i],e=E0[i],k=b-a,g=ss(0.,.55,k)*ss(0.,.55,e-b);
   if(g>.002){
     vec2 v=vec2(p.x*1.37+.5,.5-(p.y-Y0[i])*15.);
     if(max(abs(v.x-.5),abs(v.y-.5))<.5)c=mix(c,vec3(.84,.95,1.)*(.92+.08*sin(b*.8)),textureLod(B,vec2(v.x,(v.y+float(i))/8.),.35).a*g*.96);
   }
 }
 // Fade up from black, and down at the end; 2.35:1 frame.
 c*=ss(0.,1.05,b)*(1.-ss(35.35,36.1,b));
 c*=step(abs(p.y),.431);
 O=vec4(c,1.);
}
