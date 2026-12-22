// PASS 0 shade the scene to HDR, 1 lens and lettering to the screen
uniform highp sampler2D B[3];
// 0: depth,speed,letter | 1: thickness | 2: grid momentum,mass   (pass 1: HDR, text)
// R0 = beat, phase, beats into phase, kick   R1 = camera, particle mass   R2 = target
// R3 = ball, radius (pass 1: two text rows and their alphas   R4 = width, height, -, -
uniform vec4 R[5];
#ifdef VS
void main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}
#else
out vec4 O;
float hash(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);}

#if PASS==0
const vec3 L=vec3(-.46,.82,.34);

float soft(vec3 d,vec3 l,float a){return smoothstep(a,a+.07,dot(d,l));}
vec3 env(vec3 d){
  return mix(vec3(.0015,.002,.005),vec3(.012,.022,.05),smoothstep(-.1,.8,d.y))
    +vec3(2.6,2.4,2.2)*soft(d,L,.9)
    +vec3(.045,.06,.12)*exp(-abs(d.y)*9.);
}
float slice(vec2 p,float k){return textureLod(B[2],(p+.5+vec2(128,64)*vec2(mod(k,8.),floor(k/8.)))/vec2(1024,384),0.).w;}
// density of matter, straight from the simulation grid
float mass(vec3 p){
  if(p!=clamp(p,vec3(2),vec3(125,61,45)))return 0.;
  return min(mix(slice(p.xy,floor(p.z)),slice(p.xy,floor(p.z)+1.),fract(p.z))*.14,1.);
}
float shadow(vec3 p){
  float s=0.;
  for(float i=1.;i<22.;i++)s+=mass(p+L*i*1.7);
  return exp(-s*.22);
}
// the floor of the glass tank
vec3 back(vec3 ro,vec3 rd){
  vec3 c=env(rd),h=vec3(61.5,29.5,21.5);
  float t=(2.4-ro.y)/rd.y;
  if(t>0.){
    vec3 p=ro+rd*t;
    float in_=step(abs(p.x-64.),h.x)*step(abs(p.z-24.),h.z);
    vec2 g=abs(fract(p.xz/8.+.5)-.5)*8.;
    vec3 col=(in_*(vec3(.022,.028,.042)+.045*mod(floor(p.x/8.)+floor(p.z/8.),2.))+.003)*(.2+2.4*shadow(p))
      +vec3(.04,.14,.24)*exp(-min(g.x,g.y)*7.)*(.05+.3*in_)*(1.+3.*R[0].w);
    c=mix(c,col,exp(-t*.0028));
  }
  return c;
}

void main(){
  ivec2 c=ivec2(gl_FragCoord.xy);
  vec2 p=(gl_FragCoord.xy-.5*R[4].xy)/R[4].y/1.6,uv=gl_FragCoord.xy/R[4].xy;
  float ph=R[0].y;
  vec3 ro=R[1].xyz,f=normalize(R[2].xyz-ro),r=normalize(cross(f,vec3(0,1,0))),u=cross(r,f);
  vec3 ray=r*p.x+u*p.y+f,rd=normalize(ray),col;
  vec4 a=texelFetch(B[0],c,0),th=textureLod(B[1],uv,0.);
  float thick=th.x*.3,speed=th.y/(th.x+1e-4);
  vec3 q=ro-R[3].xyz;
  float b=dot(q,rd),h=b*b-dot(q,q)+R[3].w*R[3].w,bt=-b-sqrt(max(h,0.));
  // the chrome ball, if it is in front of the matter
  if(R[3].w>0.&&h>0.&&bt>0.&&(a.x<=0.||bt<a.x*length(ray))){
    col=back(ro+rd*bt,reflect(rd,normalize(ro+rd*bt-R[3].xyz)))*.9+.01;
    a.x=0.;
  }
  else col=back(ro,rd);
  if(a.x>0.&&ph!=3.){
    q=ro+ray*a.x;
    // normal from the smaller of the two depth differences on each axis
    vec3 d[2];
    for(int k=0;k<2;k++){
      ivec2 o=ivec2(1-k,k);
      float za=texelFetch(B[0],c+o,0).x,zb=texelFetch(B[0],c-o,0).x,s=1.;
      if(za<=0.||(zb>0.&&abs(zb-a.x)<abs(za-a.x))){za=zb;s=-1.;}
      vec2 p2=p+vec2(o)*s/R[4].y/1.6;
      d[k]=((r*p2.x+u*p2.y+f)*za+ro-q)*s;
    }
    vec3 n=normalize(cross(d[0],d[1]));
    if(dot(n,rd)>0.)n=-n;
    float sh=shadow(q+n*1.5),ao=1.-.6*mass(q+n*3.);
    float fr=.03+.97*pow(1.-max(0.,dot(n,-rd)),5.);
    vec3 re=env(reflect(rd,n));
    float spec=pow(max(dot(n,normalize(L-rd)),0.),160.)*sh*3.;
    float dif=max(0.,dot(n,L)*.7+.3)*sh;
    if(ph==0.){
      // gelatine: one colour per letter, light scattered inside
      vec3 base=.5+.5*cos(a.z*.19+vec3(-.3,1.1,2.7));
      base*=base;
      vec3 sss=base*exp(-thick*.09);
      col=base*(dif*1.1+.12*ao)+sss*(.5+1.5*R[0].w)+col*sss*.6+re*fr+spec*2.;
    }else if(ph==2.){
      col=mix(col,mix(vec3(.16,.3,.75),vec3(1.5,.5,.14),smoothstep(34.,6.,q.y))*(.05+1.3*sh*sh)*(.4+.6*ao),1.-exp(-thick*.05));
    }else if(ph!=3.){
      // water, and the same matter as ice
      bool ice=ph>2.;
      vec3 abso=exp(-thick*(ice?vec3(.12,.04,.02):vec3(.2,.06,.032)));
      vec3 w=back(q,refract(rd,n,.75))*abso+(ice?vec3(.2,.45,.7)*(dif*.6+.2*ao):vec3(.001,.028,.06)*(1.-abso.g)*(.4+1.6*sh));
      w=mix(w,re,fr)+spec;
      w=mix(w,vec3(.55,.68,.75)*(dif+.3*ao),smoothstep(.1,.4,speed+a.y)*abso.g);
      col=mix(col,w,ice?smoothstep(4.,14.,R[0].z):1.);
    }
  }
  if(ph>2.5){
    // plasma: every particle is a light source
    float k=ph==3.?1.:1.-smoothstep(4.,14.,R[0].z);
    vec3 hot=mix(mix(vec3(.12,.2,1),vec3(1,.12,.45),smoothstep(.03,.25,speed)),vec3(1.3,.75,.25),smoothstep(.2,.6,speed));
    col=col*(1.-.75*k)+(hot*(th.z*.035+th.x*.0025)+max(0.,th.z-30.)*.004)*k*(1.+1.2*R[0].w);
  }
  O=vec4(col,1);
}
#else
void main(){
  vec2 uv=gl_FragCoord.xy/R[4].xy,p=(gl_FragCoord.xy-.5*R[4].xy)/R[4].y,q=uv-.5;
  vec3 col=texture(B[0],uv).rgb;
  // bloom from the mip chain
  for(float l=2.;l<8.;l++){
    vec2 e=exp2(l)/R[4].xy*.5,g=e*vec2(1,-1);
    col+=max((textureLod(B[0],uv+e,l).rgb+textureLod(B[0],uv-e,l).rgb+textureLod(B[0],uv+g,l).rgb+textureLod(B[0],uv-g,l).rgb)*.25-.5,0.)*.09;
  }
  col*=1.-dot(q,q)*.9;
  col=pow(clamp(col*(2.51*col+.03)/(col*(2.43*col+.59)+.14),0.,1.),vec3(.4545));
  // lettering: a large title and the state-of-matter readout
  for(int i=0;i<2;i++){
    vec2 m=(p+vec2(0,i==0?.24:.42))/(i==0?1.65:.85),k=i==0?R[3].xy:R[3].zw;
    if(abs(m.y)<.031&&abs(m.x)<.5){
      vec2 c=vec2(m.x+.5,(k.x+.5-m.y*16.)/8.);
      col=mix(col,vec3(.96,.98,1),texture(B[1],c).r*k.y);
    }
  }
  O=vec4(col+(hash(vec3(gl_FragCoord.xy,R[0].x))-.5)*.018,1);
}
#endif
#endif
