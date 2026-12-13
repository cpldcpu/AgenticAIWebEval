#version 300 es
precision highp float;
uniform vec4 R; // xy = resolution, z = time
out vec4 O;
// CYMA - the picture. A square steel plate hangs in a dark void; sand on it gathers along the nodal lines of
// whatever mode the music has just struck (a Chladni figure). The same MD table as music.frag drives both, so
// figure and sound cannot drift apart. Analytic ray-plane intersection: no raymarch, cheap to compile.

float hs(float n){uint x=uint(int(n))*747796405u+2891336453u;x=((x>>((x>>28)+4u))^x)*277803737u;return float((x>>22)^x)/4294967296.;}
float ss(float a,float b,float x){x=clamp((x-a)/(b-a),0.,1.);return x*x*(3.-2.*x);}

// the score, identical to music.frag: (start time, mode m, mode n, amplitude)
const vec4 MD[8]=vec4[8](vec4(8.,1.,0.,1.),vec4(16.,2.,0.,.9),vec4(24.,2.,1.,.8),vec4(32.,3.,0.,.75),vec4(40.,2.,2.,.7),vec4(48.,4.,1.,.6),vec4(56.,3.,2.,.55),vec4(68.,5.,3.,1.));
// sympathetic resonance after the last strike (shared with music.frag)
float sym(float t){return t>0.?exp(-t*.4)*ss(0.,.25,t):0.;}

void main(){
  vec2 f=gl_FragCoord.xy,q=(f-.5*R.xy)/R.y;
  float T=R.z;

  // --- camera: orbits the plate; never exactly overhead, so the look-at basis stays well conditioned ---
  float yaw=.05*T+.3*ss(56.,70.,T)*(1.-ss(72.,84.,T));   // slow orbit, faster spin during the climax
  float h=mix(.35,1.5,ss(8.,30.,T));
  h=mix(h,2.6,ss(30.,56.,T));
  h=mix(h,4.3,ss(56.,66.,T));    // climax: near top-down, the whole figure visible
  h=mix(h,.8,ss(74.,92.,T));     // settle back down for the ending
  float d=mix(5.,3.,ss(8.,30.,T));
  d=mix(d,2.3,ss(30.,56.,T));
  d=mix(d,1.9,ss(56.,66.,T));
  d=mix(d,4.2,ss(74.,95.,T));
  vec3 ro=vec3(d*sin(yaw),h,d*cos(yaw)),ta=vec3(0.,.05,0.);
  vec3 fw=normalize(ta-ro);
  vec3 rt=normalize(cross(fw,vec3(0,1,0)));
  vec3 up=cross(rt,fw);
  float fl=R.y*1.2;

  // --- the void: near-black with a faint cool gradient and slow dust ---
  vec3 col=mix(vec3(.002,.003,.006),vec3(.008,.01,.02),smoothstep(-.6,.8,q.y));
  vec2 sp=floor((q+vec2(2.3))*420.);
  float du=hs(sp.x*7919.+sp.y*104729.);
  col+=vec3(.5,.6,.8)*step(.998,du)*(.3+.7*hs(du*13.+floor(T*.5)));

  // --- the plate: a ray hits the y=0 plane inside the square; sand glows on the nodal lines of D ---
  vec3 rd=normalize(fw*fl+rt*(f.x-.5*R.x)+up*(f.y-.5*R.y));
  if(rd.y<-.001){
    float tp=-ro.y/rd.y;
    vec2 uv=(ro+rd*tp).xz;
    float mx=max(abs(uv.x),abs(uv.y));
    if(mx<=1.){
      // sum the eight mode events: displacement D and its gradient (for the sheen normal).
      // The visual decay is much slower than the audio's: sand stays on the nodal lines between strikes,
      // so the figures accumulate and overlap instead of vanishing in the gaps.
      float D=0.,gx=0.,gz=0.,E=0.;
      for(int j=0;j<8;j++){
        vec4 md=MD[j];
        float t=T-md.x;
        if(t>0.){
          float a=md.w*(1.+2.*sym(T-68.))*ss(0.,.15,t)*exp(-t*(.05+.018*(md.y+md.z)));
          E+=a;
          // mode shape cos(m pi (u+1)/2) cos(n pi (v+1)/2); the gradient is analytic, for the sheen normal
          float pu=1.5708*md.y*(uv.x+1.),pv=1.5708*md.z*(uv.y+1.);
          float cu=cos(pu),su=sin(pu),cv=cos(pv),sv=sin(pv);
          D+=a*cu*cv;
          gx-=a*md.y*1.5708*su*cv;
          gz-=a*md.z*1.5708*sv*cu;
        }
      }
      // normal from the analytic gradient; the relief is kept small so the plate still reads as a plate
      vec3 N=normalize(vec3(-gx*.12,1.,-gz*.12));
      // sand gathers where D is zero: the nodal lines glow. Before the first strike E is 0 and the plate is blank steel.
      float w=.09;
      float sand=exp(-D*D/(w*w))*min(E,1.);
      vec3 L=normalize(vec3(.5,.9,.25));
      float sh=pow(max(dot(N,normalize(L-rd)),0.),90.)*(.12+.88*sand);   // the sheen rides the lines, not the whole plate
      float fog=exp(-tp*.06);
      vec3 pc=vec3(.016,.018,.028)*fog+vec3(.5,.55,.65)*sh*.4*fog;
      // sand colour drifts slowly through the intro; peaks kept below ~.7 so ACES does not desaturate them (lesson of 33)
      vec3 sc=mix(vec3(.72,.66,.55),vec3(.5,.68,.85),.5+.5*sin(T*.19));
      pc+=sc*sand*fog;
      // glitter: a few grains twinkle along the lines; cell size and seed stay constant (devlog gotcha)
      vec2 cell=floor(uv*160.);
      float gr=hs(cell.x*31.+cell.y*17.);
      pc+=vec3(.9,.85,.7)*step(.985,gr)*sand*(.4+.6*sin(T*3.+gr*40.));
      // rim: the plate edge glows with total activity
      float rim=exp(-(1.-mx)*70.);
      pc+=mix(vec3(.2,.5,.7),vec3(.8,.5,.2),min(E,1.))*rim*(.05+.6*min(E,1.));
      col=pc;
    }
  }
  O=vec4(col,1.);
}