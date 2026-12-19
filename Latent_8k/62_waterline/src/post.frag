#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float st(float x){return clamp(x,0.,1.);}
float S(float a,float b,float x){return smoothstep(a,b,x);}
float tx(vec2 p,int r,float y,float z){vec2 q=(p-vec2(0,y))/z;q=vec2(q.x/16.+.5,.5-q.y);return q.x<0.||q.x>1.||q.y<0.||q.y>1.?0.:texture(B,vec2(q.x,(float(r)+q.y)/4.)).a;}
void main(){
vec2 u=gl_FragCoord.xy/R.xy,p=(gl_FragCoord.xy-.5*R.xy)/R.y;
float t=R.z,w=0.,d=dot(p,p);
vec2 ox=p*(.001+.006*exp(-max(0.,t-52.5)*2.)*step(52.5,t))*d;
vec3 c=vec3(texture(A,u+ox).r,texture(A,u).g,texture(A,u-ox).b),b=vec3(0),s=b;
for(int i=2;i<7;i++){vec4 q=textureLod(A,u,float(i));b+=q.rgb*st(q.a)*float(i);w+=float(i);}
for(int i=-5;i<6;i++){vec4 q=textureLod(A,u+vec2(float(i)*.015,0),4.);s+=q.rgb*exp(-abs(float(i))*.6)*max(0.,q.a-.8);}
c=(c+b/w*.8+s*.04+vec3(1.5,1,.8)*exp(-abs(t-52.5)*14.))*S(0.,1.5,t)*(1.-.6*exp(-abs(t-37.5)*16.))*(1.-S(87.,91.,t));
c=clamp(c*(2.5*c+.03)/(c*(2.4*c+.6)+.14),0.,1.)*st(1.-.3*d);
float o=S(1.,2.5,t)*(1.-S(6.,7.5,t)),e=S(80.,83.,t)*(1.-S(88.,91.,t));
c=mix(c*(1.-.3*e*S(0.,.3,p.y)*S(.7,.1,abs(p.x))),vec3(1,.9,.8),st((tx(p,0,.3,.1)+tx(p,1,.2,.06))*o+(tx(p,0,.3,.1)+tx(p,1,.2,.06)+tx(p,3,.14,.05)*.8)*e));
O=vec4(pow(clamp(c+(fract(sin(dot(gl_FragCoord.xy+t*7.,vec2(127,312)))*4e4)-.5)*.01,0.,1.),vec3(.45)),1);
}
