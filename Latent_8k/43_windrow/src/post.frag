#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
// WINDROW - post: bloom from the mip chain, ACES fit, vignette, grain, captions set in Georgia from a canvas texture.
float h1(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
const vec4 GU[8]=vec4[8](vec4(8.,1.,5.,0.),vec4(13.,-1.,6.,0.),vec4(20.,1.,7.,0.),vec4(27.,-1.,8.,0.),vec4(40.,1.,9.,0.),vec4(50.,-1.,10.,0.),vec4(60.,1.,12.,0.),vec4(70.,0.,3.,0.)); // the score, so post can breathe with it
void main(){
  vec2 f=gl_FragCoord.xy,q=f/R.xy,u=q-.5;
  float T=R.z,a,l,g,wd=0.;
  for(int j=0;j<8;j++){vec4 gu=GU[j];float tt=T-gu.x;if(tt>0.)wd+=gu.y*exp(-tt*1.2)*smoothstep(0.,.3,tt);} // wind strength: post breathes with the score
  wd=min(abs(wd),1.);
  // bloom: the coarse mip levels are a blur of the bright excited strings; sum them for a soft glow
  vec3 c=vec3(texture(A,q+u*.004).r,texture(A,q).g,texture(A,q-u*.004).b),b=vec3(0); // subtle chromatic fringing at the edges
  for(l=2.;l<8.;l++)b+=textureLod(A,q,l).rgb;
  c+=b*(.02+.035*wd);                                    // bloom swells as the gusts build
  c*=1.-dot(u,u)*(1.05-.4*wd);                             // vignette loosens with the wind
  c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);                 // ACES fit (Narkowicz)
  c=pow(c,vec3(.45,.46,.5));
  c*=smoothstep(0.,1.2,T)*(1.-smoothstep(96.5,99.5,T));   // fade in, fade out to black
  // captions: eight lines of 128 px in the canvas texture; windows (start,end) and position per line
  u=(f-.5*R.xy)/R.y;
  for(int i=0;i<8;i++){
    vec4 m=vec4[8](vec4(1.,6.5,0,.02),vec4(2.,6.,0,-.30),vec4(9.,14.,-.84,-.62),vec4(20.5,25.,-.84,-.62),
                    vec4(40.5,45.5,-.84,-.62),vec4(86.,92.,0,.16),vec4(92.5,97.5,0,-.04),vec4(93.,98.,0,-.26))[i];
    a=float[8](.16,.05,.045,.045,.045,.06,.05,.042)[i];   // caption height in aspect units
    l=float[8](0.,1.,2.,3.,4.,5.,6.,7.)[i];              // which line of the texture
    vec2 p=(u-m.zw)/a;
    if(T>m.x&&T<m.y&&abs(p.y)<.5&&abs(p.x)<9.){
      vec2 o=vec2(p.x/16.+.5,(l+.5-p.y)/8.);
      float w=smoothstep(m.x,m.x+.7,T)*smoothstep(m.y,m.y-.7,T);
      c=mix(c,vec3(.93,.90,.84),texture(B,o).r*w);
    }
  }
  O=vec4(c+(h1(f+T*71.)-.5)*.025,1.);
}