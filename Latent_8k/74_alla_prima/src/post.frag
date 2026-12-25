#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A[4];
out vec4 O;
float G(vec2 p){float z=texture(A[0],p).a;return z<0.?-z*.98:z;}
vec3 paint(vec2 u){
 vec4 g=texture(A[0],u),s=texture(A[2],u);
 float t=R.z;
 vec3 c=mix(vec3(.87,.82,.73),g.rgb,smoothstep(13.,17.,t));
 return s.rgb+c*(1.-s.a);
}
float lum(vec2 u){return dot(paint(u),vec3(.3,.6,.1));}
void main(){
 vec2 q=(gl_FragCoord.xy*2.-R.xy)/R.y,a=vec2(R.x/R.y,1),p;
 float t=R.z,e=t<19.2?t:min(t<96.?mod(t,9.6):t-96.,9.),k,n,l;
 // stand back
 k=smoothstep(106.,113.,t);
 q*=1.+k*.5;q.y+=k*.02;
 vec2 u=q/a*.5+.5,h=vec2(1.3/R.y,0);
 vec3 c=paint(u);
 // contour, drawn with a thin brush
 n=texture(A[1],u*vec2(3,2)).a;
 vec2 w=(vec2(n,texture(A[1],u*2.+.5).a)-.5)*.007;
 k=.0016+.0045*smoothstep(.35,.65,n);
 float z=G(u+w),y=0.;
 for(int i=0;i<6;i++){float f=float(i)*1.047;y=max(y,log(G(u+w+k*vec2(cos(f)/a.x*1.5,sin(f)))/z));}
 y=smoothstep(.07,.2,y)*smoothstep(0.,.06,e*.4-u.x*1.1-.1*n);
 c=mix(c,vec3(.09,.11,.27),y*.8*(.6+.8*texture(A[1],u*vec2(20,14)).a));
 // relief of the paint, then the weave
 l=lum(u+h.yx*1.)-lum(u-h.yx)+lum(u-h.xy)-lum(u+h.xy);
 c*=1.+clamp(l*.55,-.13,.16);
 p=u*a*330.;
 c*=.975+.05*sin(p.x*3.14)*sin(p.y*3.14)*(.5+.5*sin((p.x+p.y)*1.57));
 // title and signature
 c=mix(c,vec3(.12,.13,.3),texture(A[3],vec2(u.x,1.-u.y)).a*(u.y<.08?smoothstep(0.,.1,t*.12-12.-u.x):smoothstep(0.,.1,t*.5-u.x-.3)*smoothstep(6.5,5.,t)));
 // frame and wall
 p=abs(q)-a;l=max(p.x,p.y);
 if(l>0.){
  vec2 f=q/a;
  k=l/.13;
  c=vec3(.84,.79,.71)*(p.x>p.y?q.x>0.?.86:.95:q.y>0.?1.04:.8)*(1.-.12*smoothstep(.7,1.,k));
  c*=.97+.06*texture(A[1],p.x>p.y?q*vec2(3,.2):q*vec2(.2,3)).a;
  c*=smoothstep(0.,.012,l);
  if(k>1.)c=vec3(.36,.46,.38)*(1.12-.16*dot(q,q)*.5)*(1.-.5*exp(-max(length(max(abs(q+vec2(0,.05))-a-.12,0.)),0.)*16.));
 }
 c*=smoothstep(115.2,113.8,t);
 O=vec4(c,1);
}
