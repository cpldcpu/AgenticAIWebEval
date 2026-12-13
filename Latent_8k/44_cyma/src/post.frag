#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
// CYMA - post: bloom from the mip chain, ACES fit, vignette, grain, captions set in Consolas from a canvas texture.
float h1(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){
  vec2 f=gl_FragCoord.xy,q=f/R.xy,u=q-.5;
  float T=R.z,a,l,g;
  // bloom: the coarse mip levels are a blur of the bright sand lines; sum them for a soft glow
  vec3 c=texture(A,q).rgb,b=vec3(0);
  for(l=2.;l<8.;l++)b+=textureLod(A,q,l).rgb;
  c+=b*.03;
  c*=1.-dot(u,u)*1.15;                                   // vignette
  c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);                 // ACES fit (Narkowicz)
  c=pow(c,vec3(.45,.46,.5));
  c*=smoothstep(0.,1.2,T)*(1.-smoothstep(96.5,99.5,T));   // fade in, fade out to black
  // captions: eight lines of 128 px in the canvas texture; windows (start,end) and position per line.
  // The two concept lines sit in a left column (m.zw=-.45 puts the row's left edge at the screen edge).
  u=(f-.5*R.xy)/R.y;
  for(int i=0;i<8;i++){
    vec4 m=vec4[8](vec4(1.,6.5,0,.05),vec4(2.,6.,0,-.34),vec4(9.5,15.5,-.45,-.40),vec4(17.5,23.5,-.45,-.40),
                    vec4(61.,68.,0,-.40),vec4(85.5,91.,0,-.36),vec4(91.5,97.,0,.0),vec4(92.,98.,0,.34))[i];
    a=float[8](.16,.05,.05,.05,.05,.05,.07,.04)[i];   // caption height in aspect units
    l=float[8](0.,1.,2.,3.,4.,5.,6.,7.)[i];              // which line of the texture
    vec2 p=(u-m.zw)/a;
    if(T>m.x&&T<m.y&&abs(p.y)<.5&&abs(p.x)<8.){   // <8 keeps o.x inside [0,1]: no REPEAT wrap stray copies
      vec2 o=vec2(p.x/16.+.5,(l+.5-p.y)/8.);
      float w=smoothstep(m.x,m.x+.7,T)*smoothstep(m.y,m.y-.7,T);
      c=mix(c,vec3(.93,.90,.84),texture(B,o).r*w);
    }
  }
  O=vec4(c+(h1(f+T*71.)-.5)*.025,1.);
}