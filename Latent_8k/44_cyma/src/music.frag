#version 300 es
precision highp float;
out vec4 O;
// CYMA - the soundtrack. One pixel = one stereo sample at 48 kHz: xy is the dry mix, zw the send to the hall in main.js.
// A square steel plate is bowed and struck. Every strike excites the plate's own mode (m,n); on a square membrane its
// frequency is f0*sqrt(m^2+n^2), so the modes beat against the harmonic bow drone. The same MD table as scene.frag
// drives both, so figure and sound cannot drift apart. 60 BPM, bar = 4 s, root D; 100 s = 25 bars.

float T; // seconds, from the sample index
float hs(float n){uint x=uint(int(n))*747796405u+2891336453u;x=((x>>((x>>28)+4u))^x)*277803737u;return float((x>>22)^x)/4294967296.;}
float fq(float m){return 440.*exp2((m-69.)/12.);}
float sn(float x){return sin(6.2832*x);}
float ss(float a,float b,float x){x=clamp((x-a)/(b-a),0.,1.);return x*x*(3.-2.*x);}

// the score, identical to scene.frag: (start time, mode m, mode n, amplitude). Higher modes die faster.
const vec4 MD[8]=vec4[8](vec4(8.,1.,0.,1.),vec4(16.,2.,0.,.9),vec4(24.,2.,1.,.8),vec4(32.,3.,0.,.75),vec4(40.,2.,2.,.7),vec4(48.,4.,1.,.6),vec4(56.,3.,2.,.55),vec4(68.,5.,3.,1.));
// sympathetic resonance after the last strike: every earlier mode rings on a little longer (shared with scene.frag)
float sym(float t){return t>0.?exp(-t*.4)*ss(0.,.25,t):0.;}
// band-shaped noise: white noise averaged over a short window (after intro 43's wnd); wider window = darker
float wnd(float n,float w){float s=0.;for(int k=0;k<4;k++)s+=hs(n-float(k)*w);return s/4.-.5;}

// one struck plate mode: a detuned pair for beating, harmonics that die faster the higher they are; t = seconds since the strike
float strk(float t,float f,float dec){
  if(t<0.)return 0.;
  float a=1.-exp(-t*70.),d=exp(-t*dec);
  return (sn(f*t)+.6*sn(f*t*1.0045)+.4*sn(2.*f*t*.998)+.2*sn(3.*f*t*1.002))*a*d;
}

void main(){
  T=(floor(gl_FragCoord.y)*4096.+floor(gl_FragCoord.x))/48e3;
  vec2 m=vec2(0.),y=vec2(0.);
  float t,e,f,v,b,E=0.;

  // --- the struck modes: eight events from the shared table, panned in a slow circle as they arrive ---
  for(int j=0;j<8;j++){
    vec4 md=MD[j];
    t=T-md.x;
    if(t>0.){
      float dec=.2+.09*(md.y+md.z);
      f=fq(38.+12.*log2(max(sqrt(md.y*md.y+md.z*md.z),1.)));  // plate mode frequency: D2 * sqrt(m^2+n^2)
      e=strk(t,f,dec)*(1.+2.*sym(T-68.))*md.w;
      E+=md.w*(1.+2.*sym(T-68.))*exp(-t*dec);                  // total activity, drives the bow scrape and the air
      float pa=float(j)*.7854+1.;                                // the pan walks a circle over the eight strikes
      m+=e*.13*vec2(.5+.45*cos(pa),.5+.45*sin(pa));
      y+=e*.08;
    }
  }

  // --- rim taps: from T=30, one per beat (60 BPM), the last four always ringing ---
  if(T>29.9&&T<78.){
    float bt=floor(T);
    for(int j=0;j<4;j++){
      t=T-(bt-float(j));
      if(t>=0.&&t<1.5){
        f=fq(50.+7.*mod(bt-float(j),3.));            // D3 A3 E4: open fifths, plate-like
        v=strk(t,f,.9)*(.35+.65*hs(bt-float(j)+7.*float(j)));
        b=wnd(T*48e3,1.)*exp(-t*50.);
        m+=v*.1*vec2(.6+.4*mod(bt-float(j),2.),1.-.4*mod(bt-float(j),2.));  // alternating pan
        y+=v*.07+b*.04;
      }
    }
  }

  // --- the bow: a sustained D stack that enters at T=14 and breathes with the figure's total activity ---
  if(T>13.9){
    e=.5+.5*ss(14.,30.,T);
    float tr=.7+.3*sn(T*.4);                            // slow tremolo, like a bow changing pressure
    for(float h=1.;h<9.;h+=1.){
      f=fq(38.+12.*log2(h));                              // harmonic stack on D: exact multiples of the fundamental
      v=(sn(f*T)+.5*sn(f*T*1.003+hs(h)))*tr/pow(h,1.15);
      m+=v*.05*e; y+=v*.04*e;
    }
    b=wnd(T*48e3,4.+20.*min(E,1.5));                       // bow scrape: the window widens as the figure grows
    m+=b*.03*e;y+=b*.02*e;
  }

  // --- sub boom at the climax strike, T=68 ---
  if(T>67.9&&T<74.){
    t=T-68.;
    e=exp(-t*.9)*ss(0.,.05,t);
    v=(sn(fq(26.)*t)+.5*sn(fq(38.)*t))*e;
    m+=v*.18;y+=v*.2;
  }

  // --- air: wide quiet noise swelling into the climax, gone by T=79 ---
  if(T>56.&&T<80.){
    b=wnd(T*48e3,2.+8.*ss(56.,68.,T))*(1.-ss(72.,79.,T));
    m+=b*.05;y+=b*.08;
  }

  // --- the ending: the plate cools down, four pings one per bar, its own mode ratios descending back to the fundamental ---
  if(T>83.9){
    float bt=floor((T-84.)/4.);
    t=T-84.-bt*4.;
    if(bt<4.&&t>=0.){
      float r=float[4](5.83,4.12,3.,2.)[int(bt)];          // sqrt(34), sqrt(17), 3, 2: the plate's own ratios
      f=fq(38.+12.*log2(r));
      v=strk(t,f,.35)*(1.-ss(90.,98.,T));
      m+=v*.09*vec2(.5+.4*cos(bt*2.),.5+.4*sin(bt*2.));
      y+=v*.12;
    }
  }

  // --- master arc: quiet opening, build from the first strike, settle after the climax, fade to silence ---
  e=.3+.7*ss(8.,44.,T);
  e*=1.-.6*ss(74.,84.,T);
  e*=smoothstep(0.,1.5,T)*(1.-ss(95.,99.5,T));
  O=vec4(m,y)*e;
}