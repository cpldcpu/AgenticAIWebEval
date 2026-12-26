// BURNING GLASS. PASS 0: the water bends a grid of sunlight (vertex). PASS 1: its brightness. PASS 2: the pool.
precision highp float;
// R[0] viewport, time, caustic size   R[1..4] lens matrices (inverse, forward, twice)   R[5] lens offsets
// R[6] lens weights, waves, colour shift   R[7] eye, zoom   R[8] yaw, pitch, grid, fade
// R[9] sun colour, night   R[10] water shade   R[11] sky   R[12..19] drops: place, age, strength
uniform vec4 R[20];
uniform sampler2D B[4];

// where a ray that entered at u reaches the floor: two solved lenses, travelling waves, rings from drops
vec2 disp(vec2 u){
  vec2 d=R[6].x*(mat2(R[2].xy,R[2].zw)*textureLod(B[0],mat2(R[1].xy,R[1].zw)*(u-.5-R[5].xy)+.5,0.).xy)
        +R[6].y*(mat2(R[4].xy,R[4].zw)*textureLod(B[1],mat2(R[3].xy,R[3].zw)*(u-.5-R[5].zw)+.5,0.).xy);
  for(int i=0;i<14;i++){
    float n=float(i);
    vec2 k=floor(vec2(cos(n*2.4+.3),sin(n*2.4+.3))*(3.+n*.55)+.5);
    float l=length(k);
    d+=R[6].z*.065/(l*l*sqrt(l))*cos(6.2832*dot(k,u)+R[0].z*.55*sqrt(l)+n*n*1.7)*k;
  }
  for(int i=12;i<20;i++){
    vec2 v=u-R[i].xy;
    float r=length(v)+.0001, x=(r-R[i].z*.2)*55.;
    d+=v/r*sin(x)*exp(-x*x*.08-R[i].z*1.3)*R[i].w*min(R[i].z*6.,1.);
  }
  return d;
}

#if PASS==0
out vec2 o;
void main(){
  int G=int(R[8].z), c=gl_VertexID/6, v=gl_VertexID%6;
  ivec2 q=ivec2(c%G,c/G);
  if(v==1||v>3) q.x++;
  if(v==2||v==3||v==5) q.y++;
  o=vec2(q)/float(G)*1.24-.12;
  gl_Position=vec4((o+disp(o)*R[6].w)*2.-1.,0,1);
}
#endif

#if PASS==1
in vec2 o;
out vec4 O;
void main(){
  vec2 a=dFdx(o), b=dFdy(o);
  O=vec4(min(abs(a.x*b.y-a.y*b.x)*R[0].w*R[0].w,24.));
}
#endif

#if PASS==2
out vec4 O;
float hash(vec2 p){
  vec3 q=fract(p.xyx*.1031);
  q+=dot(q,q.yzx+33.33);
  return fract((q.x+q.y)*q.z);
}
vec3 sky(vec3 d){
  vec3 L=normalize(vec3(.3,.72,-.62));
  float s=max(dot(d,L),0.), night=R[9].w;
  float cl=sin(d.x*9.+sin(d.z*11.))*sin(d.z*7.+2.*sin(d.x*5.));
  vec3 c=mix(R[11].rgb*1.3+R[9].rgb*.25,R[11].rgb*.7,clamp(d.y*1.25-.1,0.,1.));
  c=mix(c,R[9].rgb*.8+R[11].rgb*.5,smoothstep(.15,1.1,cl)*.8*(1.-night*.85));
  vec2 g=d.xz/(d.y+.5)*40.;
  c+=step(.985,hash(floor(g)))*smoothstep(.35,0.,length(fract(g)-.5))*smoothstep(.3,.6,d.y)*night*2.;
  // the sun by day, a crescent by night
  float moon=smoothstep(.9975,.9978,dot(d,L))-smoothstep(.9972,.9976,dot(d,normalize(vec3(.335,.72,-.605))));
  c+=max(moon,0.)*night*vec3(1.6,1.7,1.9);
  return c+R[9].rgb*(pow(s,1500.)*40.*(1.-night)+pow(s,60.)*.6);
}
float box(vec3 o,vec3 d){
  vec3 t=(mix(vec3(-2,0,-2),vec3(2,3,2),step(0.,d))-o)/d;
  return min(t.x,min(t.y,t.z));
}
// lit tiles at a point of floor or wall
vec3 tiles(vec3 p,float foot){
  bool ground=p.y<.002;
  // which wall: its two coordinates, and a number of its own
  vec2 t=p.xy;
  float k=p.z*.085;
  if(abs(p.x)>1.998) t=p.zy, k=p.x*.155;
  if(ground) t=p.xz, k=0.;
  vec2 c=t*4., g=abs(fract(c)-.5);
  float w=max(foot*4.,.012);
  float grout=mix(smoothstep(.485-w,.485+w,max(g.x,g.y)),.06,smoothstep(.12,.6,w));
  vec3 alb=mix(vec3(.5,.66,.7)*(.84+.32*hash(floor(c)+k*137.)),vec3(.16,.22,.25),grout);
  if(!ground&&p.y<.25) alb*=vec3(.45,.62,.8);
  vec3 light, amb=R[10].rgb;
  float ao;
  if(ground){
    vec2 u=p.xz/4.+.5;
    light=textureLod(B[2],u,log2(max(foot*400.,1.))).rgb*(.72+.3*textureLod(B[3],u*1.7+.31,1.+log2(max(foot*218.,1.))).rgb);
    ao=.55+.45*smoothstep(0.,.45,2.-max(abs(p.x),abs(p.z)));
  } else {
    light=textureLod(B[3],t/vec2(4,4.2)+k,log2(max(foot*128.,1.))).rgb*.5*(.35+.22*p.y);
    ao=.6+.4*smoothstep(0.,.5,p.y);
    amb*=.55+.3*p.y;
  }
  return alb*(amb*ao+light*R[9].rgb*.82*exp(-(3.-p.y)*.03));
}
vec3 water(vec3 col,float d){
  return col*exp(-vec3(.16,.052,.036)*d)+R[10].rgb*vec3(.34,1.05,.9)*(1.-exp(-d*.13));
}
void main(){
  vec2 q=(gl_FragCoord.xy-.5*R[0].xy)/R[0].y*R[7].w;
  float cy=cos(R[8].x), sy=sin(R[8].x), cp=cos(R[8].y), sp=sin(R[8].y);
  vec3 fw=vec3(sy*cp,sp,-cy*cp), rt=vec3(cy,0,sy), up=cross(rt,fw);
  vec3 d=normalize(fw+q.x*rt+q.y*up), o=R[7].xyz;
  float t=box(o,d), px=R[7].w/R[0].y;
  vec3 p=o+d*t, col;
  if(p.y>2.998){
    // the surface from below: a window to the sky, a mirror outside it
    vec2 s=disp(p.xz/4.+.5)*5.6;
    for(int i=0;i<5;i++){
      float n=float(i);
      vec2 k=vec2(cos(n*2.4+1.),sin(n*2.4+1.))*(5.+n*3.7);
      s+=k/dot(k,k)*.16*cos(dot(k,p.xz)+R[0].z*(1.4+.35*n)+n*4.);
    }
    vec3 n=normalize(vec3(s.x,-1,s.y));
    vec3 air=refract(d,n,1.333), rf=reflect(d,n);
    rf.y=-abs(rf.y);
    float tr=box(p-vec3(0,.001,0),rf);
    col=water(tiles(p+rf*tr,(t+tr)*px/max(.25,abs(rf.y))),tr);
    if(dot(air,air)>0.) col=mix(sky(air),col,.02+.98*pow(1.-clamp(air.y,0.,1.),5.));
  } else {
    float slope=d.x;
    if(p.y<.002) slope=d.y;
    col=tiles(p,t*px/max(.3,abs(slope)));
  }
  col=water(col,t);
  // shafts of light: the same pattern, blurred, met on the way to the eye
  float j=hash(gl_FragCoord.xy+fract(R[0].z)*91.), sh=0.;
  for(int i=0;i<24;i++){
    float s=(float(i)+j)/24.*t;
    vec3 m=o+d*s;
    float a=(3.-m.y)/3.;
    sh+=max(textureLod(B[2],(m.xz+vec2(.12,-.1)*(3.-m.y))/4.+.5,5.5-3.*a).g-.75,0.)*exp(-s*.12-(3.-m.y)*.1);
  }
  col+=R[9].rgb*vec3(.34,.7,.8)*sh*t/24.*.11;
  vec2 v=q/R[7].w*vec2(.9,1);
  col*=1.-.22*dot(v,v);
  col=1.-exp(-col*1.35);
  col*=col*(3.-2.*col)*.35+.65;
  col=pow(col*R[8].w,vec3(1./2.2));
  col+=(hash(gl_FragCoord.xy+17.+fract(R[0].z)*53.)+hash(gl_FragCoord.yx+fract(R[0].z)*29.)-1.)/255.;
  O=vec4(col,1);
}
#endif
