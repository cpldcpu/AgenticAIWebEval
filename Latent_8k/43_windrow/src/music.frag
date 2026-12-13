#version 300 es
precision highp float;
out vec4 O;
// WINDROW - the soundtrack. One pixel = one stereo sample at 48 kHz: xy is the dry mix, zw the send to the hall in main.js.
// The wind is the performer: a gust front crosses the field of strings and each string rings as it passes. The onset
// times are computed with the same schedule (GU) as scene.frag, so the score and the film cannot drift apart.
// 96 BPM, bar = 2.5 s, A aeolian (A B C D E F G), 40 bars = 100 s.

float T; // seconds, from the sample index
float hs(float n){uint x=uint(int(n))*747796405u+2891336453u;x=((x>>((x>>28)+4u))^x)*277803737u;return float((x>>22)^x)/4294967296.;}
float fq(float m){return 440.*exp2((m-69.)/12.); }
float sn(float x){return sin(6.2832*x);}
float ss(float a,float b,float x){x=clamp((x-a)/(b-a),0.,1.);return x*x*(3.-2.*x);}

// gust schedule, identical to scene.frag: (start, direction, speed). Direction 0 = standing gust.
const vec4 GU[8]=vec4[8](vec4(8.,1.,5.,0.),vec4(13.,-1.,6.,0.),vec4(20.,1.,7.,0.),vec4(27.,-1.,8.,0.),vec4(40.,1.,9.,0.),vec4(50.,-1.,10.,0.),vec4(60.,1.,12.,0.),vec4(70.,0.,3.,0.));
// row A tuning: thirteen strings, semitones above A3 (57), following the aeolian scale upwards
const float SC[13]=float[13](0.,2.,4.,5.,7.,9.,11.,12.,14.,16.,17.,19.,24.);

// a wind-excited string: harmonics with per-harmonic decay (higher die faster), soft attack as the gust arrives,
// slight inharmonicity so it is not organ-like. t = seconds since the string was struck.
float str(float t,float f,float s){
  if(t<0.)return 0.;
  float a=1.-exp(-t*90.);            // attack: the string takes a moment to speak
  float d=exp(-t*(1.2+40./s)/s);     // overall decay, longer for bigger strings (s)
  float v=0.;
  for(float h=1.;h<9.;h+=1.)v+=sn(f*h*t*(1.+.0004*h*h))*a/h/pow(h,.35)*exp(-t*h*.35/s);
  return v*d*a;
}

// band-shaped noise: white noise averaged over a short window, then shaped by an envelope e (the gust).
// Stateless: the noise is a function of the sample index, so windows are evaluated analytically.
float wnd(float n,float w){float s=0.;for(int k=0;k<4;k++)s+=hs(n-float(k)*w);return s/4.-.5;}

void main(){
  T=(floor(gl_FragCoord.y)*4096.+floor(gl_FragCoord.x))/48e3;
  vec2 m=vec2(0.),y=vec2(0.);
  float t,e,f,v,s,b;

  // --- the wind bed: low noise that swells with every gust, present from the start ---
  e=0.;
  for(int j=0;j<8;j++){
    vec4 gu=GU[j];
    float tt=T-gu.x;
    if(tt>0.)e+=exp(-tt*(gu.z>0.?1.6:.7))*ss(0.,.4,tt);
  }
  e=min(e,2.);
  s=wnd(T*48e3,3.+20.*e);                       // window widens as the wind rises: darker, louder
  b=s*(.05+.5*e)*(.6+.4*sn(T*.23));              // slow amplitude breathing
  m+=b*vec2(.9,1.);y+=b*.4;

  // --- row A: thirteen strings struck as each gust front crosses them ---
  for(int i=0;i<13;i++){
    float x=-6.+float(i);
    float f0=fq(57.+SC[i]);                       // tuning of string i
    float sz=mix(.6,1.6,hs(float(i)*2.3));         // size: longer strings ring longer and lower
    for(int j=0;j<8;j++){
      vec4 gu=GU[j];
      float tk;
      if(gu.z>0.)tk=gu.x+abs(x)/gu.z; else tk=gu.x; // when the front reaches this string
      t=T-tk;
      if(t>0.&&t<12.*sz){
        v=str(t,f0,sz)*(.5+.5*hs(float(i)+float(j)));  // gust strength varies a little per pass
        // pan by position: left strings left, right strings right
        m+=v*.16*vec2(clamp(.5-x/14.,0.,1.),clamp(.5+x/14.,0.,1.));
        y+=v*.1;
      }
    }
  }

  // --- row B: bass, from bar 12 (T=30): every other string an octave and more down, struck on the beat ---
  if(T>30.&&T<78.){
    float beat=floor((T-30.)/.625);                 // 96 BPM: one per beat
    for(int j=0;j<4;j++){
      float tk=30.+ (beat-float(j))*.625;          // the last four beats, ringing on
      t=T-tk;
      if(t>0.&&t<8.){
        float midi=45.+12.*mod(beat-float(j),2.);   // A2 / A3 alternating: a walking bass
        v=str(t,fq(midi),2.5)*.5;
        m+=v*.3*vec2(.7,1.);y+=v*.25;
      }
    }
  }

  // --- the pad: sustained aeolian chords, one per two bars, from bar 8 (T=20) ---
  if(T>20.&&T<80.){
    float bar=floor((T-20.)/5.);                    // two bars per chord
    int ci=int(mod(bar,4.));
    // Am(add9) F(maj7) C(add9) G(sus): modal, airy, no strong cadence; flattened to one array (no 2-D arrays in GLSL ES 3.00)
    const float CH[16]=float[16](57.,60.,64.,59., 53.,57.,60.,64., 48.,52.,55.,62., 55.,59.,62.,67.);
    e=T<70.?.5+.5*ss(20.,40.,T):1.-ss(70.,80.,T);  // swells into the climax, fades for the ending
    float tt=mod(T-20.-bar*5.,5.);
    for(int k=0;k<4;k++){
      f=fq(CH[ci*4+k]);
      v=(sn(f*T)+.4*sn(2.*f*T+hs(float(k))*.3)+.2*sn(3.*f*T))*(1.-exp(-tt*2.))*exp(-max(tt-3.,0.)*2.);
      m+=v*.02*e*vec2(.8+.2*float(k),1.-.2*float(k));
      y+=v*.03*e;
    }
  }

  // --- the climax shimmer, bars 24-28 (T=60-70): high partials on every gust peak ---
  if(T>59.&&T<71.){
    t=T-60.;
    e=ss(0.,2.,t)*(1.-ss(8.,10.,t));
    f=fq(81.); // A5
    v=(sn(f*t)+.5*sn(1.5*f*t)+.3*sn(2.*f*t))*e*(.5+.5*sn(t*4.));
    m+=v*.05;y+=v*.15;
  }

  // --- the last gust, T=70: everything rings at once, then the wind dies ---
  if(T>69.9&&T<84.){
    t=T-70.;
    e=exp(-t*.55)*ss(0.,.15,t);
    // a low A drone under the decaying field
    v=(sn(fq(33.)*t)+.5*sn(fq(45.)*t))*e;
    m+=v*.2;y+=v*.3;
  }

  // --- the ending, bars 32-40 (T=80-100): one sparse high note per bar, very long decay, wind fades to nothing ---
  if(T>80.){
    float bar=floor((T-80.)/2.5);
    t=T-80.-bar*2.5;
    if(bar<7.&&t>=0.){
      // E5 A4 C5 G4 ... drifting, each ringing into the next
      float midi=float[7](76.,69.,72.,67.,74.,69.,76.)[int(bar)];
      v=str(t,fq(midi),4.)*.3*(1.-ss(85.,97.,T));
      m+=v*.12*vec2(.6+.4*mod(bar,2.),1.-.4*mod(bar,2.));
      y+=v*.3;
    }
  }

  // --- master arc: quiet opening, build through the middle, sudden drop at 70, fade to silence ---
  e=.5+.3*ss(10.,30.,T)+.4*ss(40.,60.,T);
  e*=1.-.85*ss(70.,74.,T);          // the wind dies after the last gust
  e*=smoothstep(0.,2.,T)*(1.-ss(96.,100.,T));
  O=vec4(m,y)*e;
}