#version 300 es
precision highp float;
uniform vec4 R; uniform sampler2D A,B; out vec4 O;
float S(float a,float b,float x){return smoothstep(a,b,x);}
float tx(vec2 p,int r,float y,float z){vec2 q=(p-vec2(0.,y))/z;q=vec2(q.x/16.+.5,.5-q.y);return q.x<0.||q.x>1.||q.y<0.||q.y>1.?0.:texture(B,vec2(q.x,(float(r)+q.y)/4.)).a;}
void main(){
 vec2 u=gl_FragCoord.xy/R.xy,p=(gl_FragCoord.xy-.5*R.xy)/R.y;
 float t=R.z,d=dot(p,p);
 vec2 ox=p*(.0012+.004*exp(-abs(t-15.)*1.5)*step(15.,t)+.004*exp(-abs(t-60.)*1.5)*step(60.,t))*d;
 vec3 c=vec3(texture(A,u+ox).r,texture(A,u).g,texture(A,u-ox).b),b=vec3(0),s=b; float w=0.;
 for(int i=2;i<7;i++){vec4 q=textureLod(A,u,float(i));b+=q.rgb*clamp(q.a,0.,1.)*float(i);w+=float(i);}
 for(int i=-5;i<6;i++){vec4 q=textureLod(A,u+vec2(float(i)*.015,0.),4.);s+=q.rgb*exp(-abs(float(i))*.6)*max(0.,q.a-.8);q=textureLod(A,u+vec2(0.,float(i)*.015),4.);s+=q.rgb*exp(-abs(float(i))*.6)*max(0.,q.a-.8);}
 float fl=max(exp(-abs(t-15.)*6.),exp(-abs(t-30.)*6.));
 fl=max(fl,max(exp(-abs(t-45.)*6.),exp(-abs(t-60.)*6.)));
 c=(c+b/w*.8+s*.04+vec3(1.5,1.,.8)*fl*.12)*S(0.,1.5,t)*(1.-S(88.,90.,t));
 c=clamp(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0.,1.)*(1.-.55*d);
 float o=S(1.,2.5,t)*(1.-S(6.5,8.,t)),e=S(80.,83.,t)*(1.-S(88.,89.5,t));
 c=mix(c*(1.-.35*e*S(0.,.3,p.y)*S(.7,.1,abs(p.x))),vec3(.95,.88,.7),
   (tx(p,0,.30,.10)+tx(p,1,.20,.06)+tx(p,2,.14,.05)*.9)*o
  +(tx(p,0,.30,.10)+tx(p,1,.20,.06)+tx(p,3,.14,.05)*.8)*e);
 O=vec4(pow(clamp(c+(fract(sin(dot(gl_FragCoord.xy+t*7.,vec2(127.,312.)))*4e4)-.5)*.008,0.,1.),vec3(.5)),1.);
}
