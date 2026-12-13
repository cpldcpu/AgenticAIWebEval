#version 300 es
precision highp float;
uniform vec4 R; // xy = resolution, z = time
out vec4 O;
float T; // seconds, set in main; the sky function reads it
float wd; // signed wind strength, set in main; the sky answers the wind
// WINDROW - the picture. A field of harp strings stands in night mist; gusts of wind cross it and each string
// rings when a gust front passes its position. The same gust schedule as music.frag drives both, so sound and
// picture cannot drift apart. Strings are vertical segments projected analytically: no raymarch, cheap to compile.

float hs(float n){uint x=uint(int(n))*747796405u+2891336453u;x=((x>>((x>>28)+4u))^x)*277803737u;return float((x>>22)^x)/4294967296.;}
float ss(float a,float b,float x){x=clamp((x-a)/(b-a),0.,1.);return x*x*(3.-2.*x);}

// --- the score, shared with music.frag: 96 BPM, bar = 2.5 s, A aeolian ---
// gust events: (start time, direction, speed in units/s). Direction +1 sweeps left to right, -1 right to left,
// 0 means standing: it excites every string at once (the last, big one).
const vec4 GU[8]=vec4[8](vec4(8.,1.,5.,0.),vec4(13.,-1.,6.,0.),vec4(20.,1.,7.,0.),vec4(27.,-1.,8.,0.),vec4(40.,1.,9.,0.),vec4(50.,-1.,10.,0.),vec4(60.,1.,12.,0.),vec4(70.,0.,3.,0.));

// excitation of the string at x: rises as a gust front crosses it, then decays. The decay is slower for
// strings near the middle of the field (they read as bass), faster at the edges (treble).
float exc(float T,float x){
  float e=0.;
  for(int j=0;j<8;j++){
    vec4 gu=GU[j];
    float t;
    if(gu.z>0.){t=T-gu.x-abs(x)/gu.z;} else {t=T-gu.x;} // travelling front vs standing gust
    if(t>0.)e+=exp(-t*(1.3-0.04*abs(x)))*ss(0.,.06,t);
  }
  return e;
}

// camera path per section: lateral drift, eye height, distance — blended smoothly through the intro
vec3 cam(float T){
  float h=mix(1.4,1.6,ss(8.,30.,T)); // low eye through the first half: the strings tower overhead
  h=mix(h,5.5,ss(40.,62.,T));   // climax: high and wide
  h=mix(h,1.7,ss(74.,92.,T));   // settle back down for the ending
  float d=mix(8.,10.5,ss(8.,30.,T)); // intimate through the first half; the climax pulls back wide
  d=mix(d,19.,ss(40.,62.,T));
  d=mix(d,9.,ss(74.,95.,T));
  // lateral drift: the camera slides along the row during the gusts, so the composition is never static
  float x=2.5*sin(T*.21)*ss(8.,20.,T)*(1.-ss(66.,74.,T))+1.5*sin(T*.07);
  return vec3(x,h,d);
}

// rotate a point around the y axis by yaw (camera orbits the field during the climax)
vec3 rotY(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);}

// distance from point f to the segment a-b in screen space, in pixels
float dseg(vec2 f,vec2 a,vec2 b){vec2 e=b-a;vec2 pv=f-a;return length(pv-e*clamp(dot(pv,e)/max(dot(e,e),1e-4),0.,1.));}

// aurora: slow curtains with sharp vertical rays, hanging in a band of the upper sky
vec3 aur(float x,float y){
  float ax=x*2.+T*.04+sin(y*4.-T*.13)*.6; // curtains ripple as they drift
  float ray=pow(max(sin(ax*1.6+sin(ax*.53+T*.07)*2.),0.),3.)*(.2+.8*pow(max(sin(ax*6.3-T*.09+sin(ax*2.1)),0.),4.));
  float band=smoothstep(-.02,.18,y)*(1.-smoothstep(.35,.75,y));
  return mix(vec3(.05,.45,.28),vec3(.3,.1,.42),.5+.5*sin(ax*.7+T*.05))*ray*band;
}

// the whole sky as a function of screen coords, so the wet plain can mirror it: gradient, horizon glow,
// stars, nebula haze, two aurora layers and god rays — sampled again below the horizon with a ripple warp
vec3 sky(vec2 u){
  vec3 col=mix(vec3(.004,.006,.014),vec3(.012,.02,.045),smoothstep(-.3,.7,u.y));
  col+=vec3(.09,.045,.012)*exp(-abs(u.y+.02)*10.)*ss(68.,84.,T);
  vec2 sp=floor((u+vec2(3.7))*900.);
  float st=hs(sp.x*7919.+sp.y*104729.);
  col+=mix(vec3(.7,.8,1.),vec3(1.,.72,.5),fract(st*13.))*step(.9975,st)*ss(72.,88.,T)*(.4+.6*hs(st*7.+floor(T*2.))); // some stars burn warm
  col+=vec3(.1,.06,.16)*pow(max(sin(u.x*3.+u.y*5.+T*.05+sin(u.x*7.-T*.03)),0.),2.)*ss(60.,80.,T)*(u.y>0.?1.:0.)*.4; // nebula haze
  float aa=ss(50.,68.,T);
  col+=aur(u.x,u.y)*aa*(.45+.3*min(abs(wd),1.)+exp(-abs(T-70.)*2.)*.8); // the sky answers the wind, and flares at the climax
  col+=aur(u.x*1.7+2.+T*.03,u.y*1.25+.1)*aa*.4;   // second curtain layer: overlapping bands read as connected
  col+=vec3(.16,.4,.34)*exp(-pow((u.y-.05)*16.,2.))*aa*(u.y>0.?1.:0.)*.35; // bright line where the curtains meet the sky
  float ang=atan(max(u.y,.0)+.02,u.x);              // god rays rising from the horizon glow at the ending
  col+=vec3(.5,.3,.12)*pow(max(sin(ang*24.+T*.05),0.),8.)*exp(-abs(u.x)*.7)*ss(68.,84.,T)*(u.y>0.?1.:0.)*.3;
  return col;
}

void main(){
  vec2 f=gl_FragCoord.xy,q=(f-.5*R.xy)/R.y;
  T=R.z;
  float roll=.06*sin(T*.23)*ss(40.,55.,T)*(1.-ss(68.,78.,T)); // the world tilts gently during the climax orbit
  q=mat2(cos(roll),-sin(roll),sin(roll),cos(roll))*q;
  wd=0.;                         // signed wind strength at this moment: + blows right, - left
  for(int j=0;j<8;j++){vec4 gu=GU[j];float tt=T-gu.x;if(tt>0.)wd+=gu.y*exp(-tt*1.2)*ss(0.,.3,tt);}
  wd=clamp(wd,-1.5,1.5);
  vec3 c=cam(T);
  float yaw=.05*sin(T*.13)+.3*ss(40.,68.,T)*(1.-ss(70.,86.,T)); // slow orbit during the climax only
  vec3 ro=c;                           // eye: drifted sideways, above the ground, out along +z
  float shk=exp(-abs(T-70.)*3.5);        // the standing gust rattles the camera for a moment
  ro.x+=sin(T*91.)*shk*.12;ro.y+=cos(T*77.)*shk*.08;
  vec3 ta=vec3(c.x*.4,1.3,0.);          // look at the middle of the field, following the drift
  vec3 fw=normalize(ta-ro);
  vec3 rt=normalize(cross(fw,vec3(0.,1.,0.)));
  vec3 up=cross(rt,fw);
  float fl=R.y*(1.15+.04*sin(T*.17));               // focal length breathes: the lens is alive

  vec3 col=sky(q);                // the sky as a function; mirrored below with ripples on the plain
  // meteors: one streak per ~6 s bucket in the ending sky, crossing on a hashed diagonal
  if(T>74.)for(int k=0;k<3;k++){
    float bk=floor((T-74.)/6.+float(k)*.33),ph=fract((T-74.)/6.+float(k)*.33),h=hs(bk*3.7+float(k));
    if(h>.5&&ph<.4){
      vec2 st=vec2(mix(-1.,1.,fract(h*7.)),mix(.08,.4,fract(h*13.))),dr=normalize(vec2(1.,-.4)),pv=q-st;
      float al=dot(pv,dr),pe=length(pv-dr*al);
      col+=vec3(.8,.85,1.)*exp(-pe*pe*900.)*step(al,ph*1.6)*smoothstep(ph*1.6-.45,ph*1.6-.1,al)*(1.-ph/.4);
    }
  }

  // --- aurora lives inside sky(); the plain mirrors it with a ripple warp below ---

  // --- ground: dark wet plain below the horizon line, fogged towards it ---
  if(q.y<0.&&fw.y<-.001){
    float gd=c.y/max(-fw.y,.05);            // distance to the ground under the camera
    col=mix(col*1.6,vec3(.004,.006,.012),ss(2.,26.,gd))+sky(vec2(q.x+sin(f.y*.25+T*1.1)*.02,-q.y))*.45; // the wet plain mirrors the whole sky, rippled
    float sw=length((f-.5*R.xy)*vec2(.3,1.));
    col+=vec3(.45,.55,.8)*pow(max(sin(sw*.1-(T-70.)*7.),0.),2.)*exp(-max(T-70.,0.)*1.6)*step(70.,T)*exp(-sw*.006); // shockwave rings across the plain as the wind dies
  }

  // --- gust fronts: a soft wall of air-light sweeping across the field at each travelling gust's speed,
  //     so the front is visible arriving before and while it ignites the strings ---
  for(int j=0;j<8;j++){
    vec4 gu=GU[j];float tt=T-gu.x;
    if(tt>0.&&gu.z>0.){
      float cx=-gu.y*1.15+gu.y*tt*gu.z*.09;          // screen-space sweep, direction and speed from the score
      col+=vec3(.28,.36,.55)*exp(-pow((q.x-cx)/.3,2.))*exp(-tt*.7)*ss(0.,.4,tt)*.8;
    }
  }

  // --- the strings: two rows, thirteen in front (x -6..+6, z=0) and nine bass behind (z=-5) ---
  vec3 acc=vec3(0.);
  for(int row=0;row<2;row++){
   int n=row==0?13:9;
   float zr=row==0?0.:-5.;          // back row stands deeper in the mist
   for(int i=0;i<13;i++){
    if(i>=n)break;
    float thick=row==0?mix(.6,1.6,hs(float(i)*2.3)):2.6; // string thickness follows pitch: bass fat, treble thin
    float x=(row==0?-6.:-4.)+float(i)*(row==0?1.:1.5);
    float L=mix(2.0,3.6,hs(float(i)*1.7+3.+float(row)*7.)); // string length: some long bass, some short treble
    float e=max(min(exc(T,x),2.),max(max(exc(T,x-1.),exc(T,x+1.))*.45,0.)); // sympathetic glow in the neighbours
    float amp=e*.5+.02;                            // idle shimmer so the strings are always visible
    // vibrate in the fundamental mode: the middle swings, the ends are nodes
    float ph=T*(6.2832*mix(1.2,3.2,hs(float(i)*3.1)))+float(i);
    // fundamental mode of a plucked string: the ends are nodes, the middle is an antinode that swings
    float bow=sin(ph)*amp*.4;
    vec3 p=rotY(vec3(x,0.,zr),yaw)-ro;
    vec3 pm=rotY(vec3(x+bow,L*.5,zr),yaw)-ro;
    vec3 pt=rotY(vec3(x,L,zr),yaw)-ro;
    float z0=dot(p,fw),z1=dot(pt,fw);
    if(z0>.15&&z1>.15){
      vec2 s0=vec2(dot(p,rt),dot(p,up))*fl/z0+.5*R.xy; // screen px of base, antinode and top
      vec2 sm=vec2(dot(pm,rt),dot(pm,up))*fl/dot(pm,fw)+.5*R.xy;
      vec2 s1=vec2(dot(pt,rt),dot(pt,up))*fl/z1+.5*R.xy;
      float d=min(dseg(f,s0,sm),dseg(f,sm,s1));
      // a string is a thin line: width in pixels follows pitch and depth, not excitation.
      // Brightness carries the music; colour (cold steel -> warm amber) carries it further.
      float w=((.5*thick+.35*min(e,1.))*fl/z0*.03+.5)*(1.+z0*.03); // half-width in px; distant strings soften into the mist
      float fog=exp(-z0*.05);
      float core=exp(-d*d/(w*w));                        // crisp line profile
      float halo=w*2.2/max(d,.8);halo*=halo;              // small soft halo for the bloom to catch
      // colour: cold steel when idle, saturated amber when ringing. Keep peaks below ~0.7 so ACES
      // does not desaturate them to white (the lesson of intro 33).
      vec3 sc=mix(vec3(.28,.40,.60),vec3(1.,.45,.10),clamp(e*1.6,0.,1.));
      sc*= (.08+.62*min(e,1.))*fog/(z0*.08+1.);
      // atmospheric perspective: distant strings fade into a cold haze, which separates the rows
      sc=mix(sc,vec3(.05,.07,.12)*(1.-fog)*2.,clamp(1.-fog,0.,1.)*.6);
      acc+=sc*(core+halo*.3);
      acc+=vec3(1.,.85,.7)*exp(-length(f-s1)*.6)*min(e,1.)*.5; // a spark at the tip while it rings
      if(e>1.)acc+=sc*.15*exp(-d*d/(w*w*9.)); // motion-blur envelope of the swing: a wide soft halo while it rings hard
      // excited strings light the wet plain: a pool of colour with slow ripple rings spreading from their feet
      if(fw.y<-.001){
        float rr=length((f-s0)*vec2(.3,1.));
        acc+=sc*exp(-rr*.05)*step(f.y,s0.y)*min(e,1.)*(.4+.6*sin(rr*.4-T*5.+ph))*.5;
      }
      // reflection in the wet ground: mirror the segment below y=0, fainter and blurrier
      if(fw.y<-.001){
        vec3 pr=rotY(vec3(x,-L,zr),yaw)-ro;
        float zd=dot(pr,fw);
        if(zd>.15){
          vec2 r0=vec2(dot(pr,rt),dot(pr,up))*fl/zd+.5*R.xy;
          vec2 rb=s1-r0;
          float rh=clamp(dot(f-r0,rb)/max(dot(rb,rb),1e-4),0.,1.);
          float rd=length(f-r0-rb*rh);
          rd+=sin(f.x*.05+T*1.7+w)*w*1.5;                // the wet ground shimmers: reflections ripple
          float rg=exp(-rd*rd/(w*w*4.));
          acc+=sc*.12*fog/(zd*.08+1.)*rg;
        }
      }
    }
   }
  }
  col+=acc;

  // --- mist: a low band of fog rolling across the field, drifting with the wind ---
  float mist=exp(-max(q.y+.25,0.)*3.5);
  col=mix(col,col*.6+vec3(.02,.03,.05)*mist,mist*.5);

  // --- ground fog: three sine octaves scrolling with the gusts, hugging the plain ---
  float fg=0.;
  for(int o=0;o<3;o++){float fo=float(o);fg+=sin(q.x*(3.+fo*2.)+wd*T*(.5+fo*.3)+sin(q.y*8.-T*.4+fo)*1.5)/(fo+1.);}
  col+=vec3(.045,.06,.09)*pow(max(fg,0.),2.)*exp(-max(q.y+.16,0.)*7.)*(.3+min(abs(wd),1.));

  // --- wind streaks: thin smooth wisps of mist that sweep across the field in the direction of the
  //     current gust, so the wind has a visible direction and speed. Sines, not hash blocks: they read
  //     as filaments of fog, not scanlines. The gust schedule is shared with music.frag. ---
  float wx=q.x+sign(wd)*min(abs(wd),1.)*T*.5;   // coordinate that scrolls with the wind
  float wisp=sin(q.y*260.+wx*2.2+sin(wx*5.+q.y*40.)*2.);
  wisp=pow(max(wisp,0.),6.)*step(.62,hs(floor(q.y*260.)*3.7))*smoothstep(.12,-.1,q.y); // irregular rows, fog band only
  col+=vec3(.4,.5,.75)*wisp*mist*.12*(.08+.92*min(abs(wd),1.)); // filaments only while the wind blows

  // --- wind-blown motes: sparse specks that stretch into horizontal streaks as the gust blows harder,
  //     so speed and direction are visible even between gusts ---
  float wa=min(abs(wd),1.5);
  for(int L=0;L<3;L++){
    float fl=float(L);
    vec2 gp=vec2(q.x*(7.-wa*2.)+wd*T*(.4+fl*.3)+fl*13.,q.y*(70.+fl*50.)+fl*29.);
    vec2 id=floor(gp),fd=fract(gp)-.5;
    float h=hs(id.x*127.1+id.y*311.7+fl*74.7);
    float m=step(.985,h)*exp(-max(q.y+.12,0.)*5.)*smoothstep(.1,-.15,q.y); // sparse, fog band only; calm air is clean
    fd-=vec2((fract(h*7.)-.5)*.7,(fract(h*13.)-.5)*.6);
    col+=vec3(.55,.65,.9)*m*exp(-dot(fd,fd)*30.)*(.06+.94*min(wa,1.))* (.5+fl*.3); // motes only flare while the wind blows
  }

  O=vec4(col,1.);
}