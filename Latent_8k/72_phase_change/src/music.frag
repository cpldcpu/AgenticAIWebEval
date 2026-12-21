// 128 BPM, D minor, 54 bars. One beat = 22500 samples. RG = mix, BA = echo send.
uniform vec4 R;
#ifdef VS
void main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}
#else
out vec4 O;
// Dm Bb F C, and Gm A for the turn in the plasma act
const ivec3 CHORD[6]=ivec3[6](ivec3(62,65,69),ivec3(58,62,65),ivec3(65,69,72),ivec3(60,64,67),ivec3(67,70,74),ivec3(57,61,64));
// the theme in eighth notes: steps up the current chord, 0 holds
const int TUNE[32]=int[32](4,0,4,5,0,6,0,7,6,0,0,5,0,4,3,0,4,0,4,5,0,6,0,7,9,0,0,7,0,6,5,0);

float hz(int m){return 440.*exp2(float(m-69)/12.);}
float wave(float x){return sin(6.2831853*x);}
float noise(int n){uint h=uint(n)*1103515245u;h=(h^(h>>13u))*1274126177u;return float(h>>8u)/8388608.-1.;}
int chord(int beat){int c=beat/4%4;return beat>=144&&beat<176&&c>1?c+2:c;}
int note(int d,int c){d--;return CHORD[c][d%3]+12*(d/3);}
// band-limited saw through a resonant low-pass, as harmonic weights
float synth(float x,float cut,float res){
  float a=0.;
  for(float k=1.;k<20.;k++){
    float d=k-cut;
    a+=wave(fract(x*k))/k*(exp(-k*k/(cut*cut))+res*exp(-d*d));
  }
  return a;
}
// five detuned saws, wide in stereo
vec2 super(float f,float t,float cut){
  vec2 s=vec2(0);
  for(float i=-2.;i<3.;i++)s+=synth(f*(1.+i*.0063)*t+i*.37,cut,0.)*vec2(1.-i*.35,1.+i*.35);
  return s*.2;
}
float bell(int m,float t){return sin(6.2831853*hz(m)*t+3.*exp(-t*6.)*wave(hz(m)*3.5*t))*exp(-t*3.5)*min(1.,t*400.);}

void main(){
  int n=int(R.x)+int(gl_FragCoord.x)+int(gl_FragCoord.y)*2048;
  int bi=n/22500,c=chord(bi),s16=n/5625;
  float tb=float(n%22500)/48000.,beat=float(n)/22500.,barT=float(n%90000)/48000.,h16=float(n%5625)/48000.;
  float ns=noise(n),hp=ns-noise(n-1);
  vec2 dry=vec2(0),wet=vec2(0);
  // sections: solid 0, liquid 32, gas 96, plasma 128, crystal 176
  bool big=bi>=128&&bi<176,groove=big||(bi>=16&&bi<28)||(bi>=32&&bi<92)||(bi>=192&&bi<212),kick=groove||(bi>=8&&bi<16);
  float duck=kick?1.-.8*exp(-tb*9.):1.;

  if(kick)dry+=tanh(wave(46.*tb+4.8*(1.-exp(-tb*32.)))*2.)*exp(-tb*6.5)*(groove?.5:.35);
  if(groove){
    // syncopated second kick in the plasma act
    if(big&&(s16%16==11||s16%32==30))dry+=wave(50.*h16+3.*(1.-exp(-h16*40.)))*exp(-h16*14.)*.4;
    // snare on two and four, a fill closing every eighth bar
    float sn=bi%2==1?(ns-.6*noise(n-3))*exp(-tb*15.)*.3+wave(190.*tb)*exp(-tb*26.)*.22:0.;
    if(bi%32==31)sn+=ns*exp(-h16*30.)*(.08+tb*.5);
    dry+=sn;wet+=sn*.25;
    // swung hats
    dry+=hp*exp(-h16*(s16%2==1?140.:70.))*.09*vec2(.8,1.2);
    if(tb>.234)dry+=hp*exp(-(tb-.234)*12.)*.14*vec2(1.2,.8);
    // the acid line: resonant sixteenths with octave jumps
    if(s16%4!=0){
      int st=s16%16;
      float x=hz(CHORD[c].x-12*((st*st/3+st/5)%2+1))*h16;
      float a=synth(x,1.5+(4.+3.*sin(float(bi)*.21))*exp(-h16*18.)+(big?3.:0.),1.8);
      a=tanh(a*2.5)*.2*min(1.,h16*600.)*min(1.,(.117-h16)*200.)*duck;
      dry+=a;wet+=a*.15;
    }
  }

  // pads, chopped three-three-two in the plasma act
  vec2 p=vec2(0);
  for(int i=0;i<3;i++)p+=super(hz(CHORD[c][i]-(bi<16?12:0)),barT,bi<32?2.6:bi<96?3.:bi<128?3.+float(bi-96)*.35:big?9.:3.5);
  p=(p+wave(hz(CHORD[c].x-24)*barT)*.6)*(bi>=96&&bi<128?.17:.085)*duck*min(1.,barT*12.)*min(1.,(1.875-barT)*30.)*min(1.,beat)
    *(big?exp(-float(n%45000%16875)/8000.)*2.2:1.);
  dry+=p;wet+=p*.5;

  // bells: the theme told slowly in the cold, a running arpeggio in the plasma
  if(bi<32||(bi>=96&&bi<204)){
    int rate=bi<32?22500:big?5625:11250;
    for(int q=max(n/rate-4,0);q<=n/rate;q++){
      int d=big?1+q*5%7:TUNE[q%32];
      if(d==0)continue;
      float b=bell(note(d,chord(q*rate/22500))+12,float(n-q*rate)/48000.)*(bi<32?.16:big?.07:.13);
      vec2 pan=.5+.4*sin(float(q)*2.4)*vec2(1,-1);
      dry+=b*pan*duck;wet+=b*pan.yx*.9;
    }
  }

  // the theme: plucked over the pool, wide open in the plasma
  if(big||(bi>=48&&bi<92)||(bi>=192&&bi<212)){
    int e=n/11250%32,s=e;
    for(int i=0;i<8;i++){if(TUNE[s]!=0)break;s--;}
    float st=float(n%11250+(e-s)*11250)/48000.,f=hz(note(TUNE[s],c));
    vec2 l=super(f,st,big?11.:2.+7.*exp(-st*8.));
    if(big)l+=super(f*.5,st,7.)*.7;
    l*=min(1.,st*90.)*(.5+.5*exp(-st*5.))*.55*duck;
    dry+=l*.8;wet+=l*.75;
  }

  // every letter lands with a boom, every change of state with a crash and a snare roll before it
  for(int i=0;i<12;i++){
    float at=float(i<6?4*i+4:int[6](32,96,128,176,192,204)[i-6]),x=(beat-at)/8.+1.,it=(beat-at)*.46875;
    if(i>5&&x>0.&&x<1.){
      float st=float(n%(x<.5?11250:x<.75?5625:2813))/48000.,sn=(ns*.8+wave(185.*st))*exp(-st*30.)*x*.22;
      dry+=sn;wet+=sn*.4;
    }
    if(it<0.||it>5.)continue;
    float crash=hp*.7*exp(-it*(i<6?9.:1.6))*min(1.,it*300.);
    dry+=wave(36.*it+3.*(1.-exp(-it*12.)))*exp(-it*(i<6?3.:1.4))*.42+crash*(i<6?.14:.24);
    wet+=crash*.2;
  }

  // the last chord rings out
  O=vec4(dry,wet)*.6*(1.-smoothstep(212.,216.,beat));
}
#endif
