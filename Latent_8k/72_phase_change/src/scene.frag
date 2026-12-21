// PHASE CHANGE: MLS-MPM material point method and particle splatting.
// PASS 0 particle->grid, 1 grid update, 2 grid->particle, 3 sphere impostors, 4 depth smoothing
uniform highp sampler2DArray A; // particle state: x,J | v,phase | C | F
uniform highp sampler2D B[2];
// R0 = beat, phase, beats into phase, kick   R1 = camera, particle mass   R2 = target, pass parameter
// R4 = width, height, gravity, piston
uniform vec4 R[5];

ivec2 cell(ivec3 c){return ivec2(c.x+128*(c.z&7),c.y+64*(c.z>>3));}
float hash(float n){return fract(sin(n*91.7)*43758.5);}
vec4 S(int k,ivec2 c){return texelFetch(A,ivec3(c,k),0);}
mat3 M(int k,ivec2 c){return mat3(S(k,c).xyz,S(k+1,c).xyz,S(k+2,c).xyz);}
// quadratic B-spline weights
mat3 W(vec3 f){return mat3(.5*(1.5-f)*(1.5-f),.75-(f-1.)*(f-1.),.5*(f-.5)*(f-.5));}

#ifdef VS
#if PASS==0
out vec4 v;
void main(){
  int i=gl_VertexID/27,n=gl_VertexID%27;
  ivec2 c=ivec2(i&511,i>>9);
  vec4 P=S(0,c);
  ivec3 o=ivec3(n%3,n/3%3,n/9),b=ivec3(P.xyz-.5);
  vec3 f=P.xyz-vec3(b);
  mat3 w=W(f),C=M(2,c),I=mat3(1);
  float ph=R[0].y,J=P.w-1.;
  if(ph<.5){
    mat3 F=M(5,c);
    C-=.2*(F*transpose(F)-I)+.3*log(clamp(determinant(F),.4,2.))*I;
  }else if(ph<1.5)C-=.42*J*I;
  else if(ph<2.5)C-=.07*clamp(J,-.6,.3)*I;
  v=vec4(S(1,c).xyz+C*(vec3(o)-f),1)*w[o.x].x*w[o.y].y*w[o.z].z*R[1].w;
  gl_Position=vec4((vec2(cell(b+o))+.5)/vec2(512,192)-1.,0,1);
  gl_PointSize=1.;
}
#elif PASS==3
out vec4 v;
void main(){
  ivec2 c=ivec2(gl_VertexID&511,gl_VertexID>>9);
  vec3 f=normalize(R[2].xyz-R[1].xyz),s=normalize(cross(f,vec3(0,1,0))),q=S(0,c).xyz-R[1].xyz;
  q=vec3(dot(q,s),dot(q,cross(s,f)),dot(q,f));
  float r=(R[2].w>.5?.9:.62)*(.8+.4*hash(float(gl_VertexID)*.07));
  if(R[0].y==3.)r*=.6;
  r*=pow(R[1].w,.33); // fewer particles are each heavier and larger
  v=vec4(q.z,length(S(1,c).xyz),texelFetch(B[0],c,0).w,r);
  gl_Position=vec4(q.xy*vec2(3.2*R[4].y/R[4].x,3.2),(q.z/300.-1.)*q.z,q.z);
  gl_PointSize=3.2*r*R[4].y/q.z*(R[2].w>.5?.5:1.);
}
#else
void main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}
#endif
#else

#if PASS==2
layout(location=0) out vec4 O[8];
#else
out vec4 O;
#endif

#if PASS==0
in vec4 v;
void main(){O=v;}
#elif PASS==1
void main(){
  ivec2 c=ivec2(gl_FragCoord.xy);
  vec4 a=texelFetch(B[0],c,0);
  O=vec4(0);
  if(a.w<=0.)return;
  vec3 p=vec3(c.x%128,c.y%64,c.x/128+8*(c.y/64)),v=a.xyz/a.w;
  v.y-=R[4].z;
  // kick drum: the floor punches upward around a point that moves every beat
  float k=floor(R[0].x);
  vec2 q=vec2(24.+80.*hash(k),12.+24.*hash(k+.5))-p.xz;
  v.y+=R[0].w*.007*exp(-dot(q,q)/90.)*smoothstep(14.,3.,p.y);
  // chrome ball
  vec3 d=p-R[3].xyz;
  float l=length(d),h=R[3].w+1.-l;
  if(R[3].w>0.&&h>0.)v=mix(v,d/l*.3,min(h,1.)*.7);
  // tank walls, the left one is a piston
  if(p.y<3.){v.y=max(v.y,0.);v.xz*=.9;}
  if(p.x<3.+R[4].w)v.x=max(v.x,R[4].w>.1?.05:0.);
  if(p.z<3.)v.z=max(v.z,0.);
  v=mix(v,min(v,0.),greaterThan(p,vec3(124,60,44)));
  O=vec4(clamp(v,-.45,.45),1);
}
#elif PASS==2
// plasma forms: sphere, torus knot, galaxy
vec3 form(float n,float i){
  float u=hash(i*.0137),w=hash(i*.0291),a=u*6.2832,T=R[0].x,z=2.*w-1.,r=4.+44.*w*w;
  if(n<1.)return vec3(cos(a)*sqrt(1.-z*z),z,sin(a)*sqrt(1.-z*z))*(17.+3.*sin(8.*a+T*3.)*sin(9.*z));
  if(n<2.)return vec3((19.+8.*cos(3.*a))*cos(2.*a),8.*sin(3.*a),(19.+8.*cos(3.*a))*sin(2.*a))*vec3(1.3,1.2,.7)+w*4.;
  a=floor(u*3.)*2.0944+r*.16+T*.35+(hash(i*.53)-.5)*14./r;
  return vec3(cos(a)*r*1.15,(hash(i*.71)-.5)*9.*exp(-r*.07),sin(a)*r*.45);
}
void main(){
  ivec2 c=ivec2(gl_FragCoord.xy);
  float i=float(c.x+c.y*512),ph=R[0].y,T=R[0].x,t=R[0].z;
  vec4 P=S(0,c),V=S(1,c),H=texelFetch(B[1],c,0);
  vec3 x=P.xyz,v=vec3(0),f=x-vec3(ivec3(x-.5));
  mat3 C=mat3(0),I=mat3(1),F=M(5,c),w=W(f);
  float J=P.w;
  for(int n=ph<2.5?0:27;n<27;n++){
    ivec3 o=ivec3(n%3,n/3%3,n/9);
    vec3 g=texelFetch(B[0],cell(ivec3(x-.5)+o),0).xyz,d=vec3(o)-f;
    g*=w[o.x].x*w[o.y].y*w[o.z].z;
    v+=g;
    C+=mat3(g*d.x,g*d.y,g*d.z)*4.;
  }
  // free particles (plasma, crystal) ignore the grid
  if(ph>2.5){
    vec3 q=x*.11+T*.2,s=sin(q.yzx*vec3(1.7,1.9,2.1))+sin(q.zxy*vec3(2.3,1.3,1.1));
    C=mat3(0);
    if(ph<3.5){
      vec3 g=vec3(64,30,24)+form(mod(floor(t/8.),3.),i);
      float k=.00022,h=.982;
      if(t>=32.){ // words
        g=texelFetch(B[1],ivec2(c.x,c.y+512),0).xyz;
        k=.0007;h=.962;s*=.2;
      }
      v=V.xyz*h+(g-x)*k+s*.0011+normalize(x-vec3(64,30,24))*R[0].w*.012*hash(i);
    }else{
      // every particle flies back to where it started
      float a=clamp((t-hash(i*.0173)*4.)/6.,0.,1.);
      v=V.xyz*mix(.97,.86,a)+(H.xyz-x)*.0016*a+s*.0009*(1.-a);
    }
  }
  F=(I+C)*F;
  J*=1.+C[0][0]+C[1][1]+C[2][2];
  // an element strained too far forgets its shape instead of blowing up
  if(abs(determinant(F)-1.)>.6)F=I;
  if(ph<.5){
    // the six letters hang in the air until their beat
    if(T<H.w){x=H.xyz;v=vec3(0);C=mat3(0);F=I;}
  }else{
    F=I;
    if(ph==2.){
      J=clamp(J*.9999,.8,1.6);
      v.y+=.0002*smoothstep(26.,3.,x.y);
      vec2 q=x.xz-vec2(64,24);
      v.xz+=(vec2(-q.y,q.x)-q)*.000015*t;
    }
    J=clamp(J,.3,2.);
  }
  // melting: the matter suddenly needs more room
  if(ph==1.&&V.w!=1.)J=.62;
  x=clamp(x+v,vec3(2),vec3(125,61,45));
  O[0]=vec4(x,J);
  O[1]=vec4(v,ph);
  O[2]=vec4(C[0],0);O[3]=vec4(C[1],0);O[4]=vec4(C[2],0);
  O[5]=vec4(F[0],0);O[6]=vec4(F[1],0);O[7]=vec4(F[2],0);
}
#elif PASS==3
in vec4 v;
void main(){
  vec2 p=gl_PointCoord*2.-1.;
  float s=1.-dot(p,p);
  if(s<0.)discard;
  s=sqrt(s);
  // R2.w: 0 = depth, speed, letter   1 = thickness, additive
  O=R[2].w<.5?vec4(v.x-v.w*s,v.y,v.z,1):vec4(s,s*v.y,s*s*s*s,1)*v.w;
}
#else
void main(){
  // bilateral filter on view depth, one direction per call
  ivec2 c=ivec2(gl_FragCoord.xy),d=R[2].w<.5?ivec2(1,0):ivec2(0,1);
  vec4 a=texelFetch(B[0],c,0);
  O=a;
  if(a.x<=0.)return;
  float r=min(24.,1.44*R[4].y/a.x),s=0.,n=0.;
  for(int i=-int(r);i<=int(r);i++){
    float z=texelFetch(B[0],c+d*i,0).x,e=float(i)/r*2.,g=(z-a.x)/2.,w=exp(-e*e-g*g);
    if(z<=0.)continue;
    s+=z*w;n+=w;
  }
  O.x=s/n;
}
#endif
#endif
