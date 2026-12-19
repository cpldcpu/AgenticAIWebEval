#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;

float st(float x){return clamp(x,0.,1.);}
float S(float a,float b,float x){return smoothstep(a,b,x);}
float hs(float p){return fract(sin(p*127.1)*43758.5453);}

// sample strictly inside a 2048x1024 text canvas row or 512x128 greeting cell
float tx(vec2 p,int r,int c,int cols,float y,float z){
  vec2 q=(p-vec2(0,y))/z;
  float w=cols==1?16.:4.;
  q=vec2(q.x/w+.5,.5-q.y);
  if(q.x<0.||q.x>1.||q.y<0.||q.y>1.)return 0.;
  return texture(B,vec2((float(c)+q.x)/float(cols),(float(r)+q.y)/8.)).a;
}

void main(){
  vec2 res=R.xy;
  vec2 uv=gl_FragCoord.xy/res;
  vec2 p=(gl_FragCoord.xy-.5*res)/res.y;
  float t=R.z,bt=t*2.5,bar=floor(t/1.6);
  float kOn=step(4.,bar)*(1.-step(24.,bar))+step(28.,bar)*(1.-step(54.,bar));
  float kk=exp(-fract(bt)*6.)*kOn;

  // kaleidoscope fold in climax (bars 44-52)
  float kal=step(44.,bar)*(1.-step(52.,bar));
  vec2 sp=p;
  if(kal>.5){
    float r=length(sp);
    float a=atan(sp.y,sp.x)+t*.45;
    float s=1.04719755; // pi/3 -> 6 sectors
    a=abs(mod(a,s)-s*.5);
    sp=vec2(cos(a),sin(a))*r;
  }
  vec2 u=sp*(res.y/res)+.5;

  // row glitch displacement in intro, fills, and brief bar cuts
  float glAmt=0.;
  if(bar<4.)glAmt=.06*step(.7,fract(bt*4.))*smoothstep(6.4,0.,t);
  else if(bar==27.||bar==43.||bar==51.)glAmt=.05*(.3+fract(t/1.6)*.7);
  else if(bar>=28.&&bar<44.)glAmt=.035*exp(-fract(t/1.6)*14.);
  if(glAmt>0.){
    float row=floor(uv.y*40.)+floor(bt*4.);
    float rn=hs(row)-.5;
    if(abs(rn)>.34)u.x+=rn*glAmt;
  }

  // chromatic aberration synced to kick & climax
  float d=dot(p,p);
  float ca=.0015+.008*kk+.006*kal+.012*glAmt;
  vec2 ox=p*ca*(.5+d);
  vec3 c=vec3(texture(A,u+ox).r,texture(A,u).g,texture(A,u-ox).b);

  // mip-chain bloom weighted by scene alpha
  vec3 b=vec3(0);
  float bw=0.;
  for(int i=2;i<7;i++){
    vec4 q=textureLod(A,u,float(i));
    b+=q.rgb*st(q.a)*float(i);
    bw+=float(i);
  }
  c+=b/bw*.95;

  // cut flash on drop bars (28-44)
  if(bar>=28.&&bar<44.)c+=vec3(.9,1.,.9)*exp(-fract(t/1.6)*12.)*.45;
  // white-out on downbeat of bar 28 (t=44.8)
  c+=vec3(1.2)*exp(-abs(t-44.8)*14.)*1.2;
  // 16th strobe in bars 50-52
  if(bar>=50.&&bar<52.)c+=vec3(.8,1.,.2)*step(.5,fract(bt*2.))*.38*(.5+exp(-fract(bt*4.)*6.));

  // ACES tonemap, vignette
  c=clamp(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0.,1.)*st(1.-.28*d);

  // overlays: intro logo, greetings, outro credits (with crisp dark drop shadow)
  float tm=0.,ts=0.;
  vec3 tcol=vec3(.75,1.,.1);
  vec2 sh=vec2(.008,-.008);
  if(bar<4.){
    float gp=p.x+(hs(floor(p.y*28.)+floor(bt*4.))-.5)*.08*step(.65,fract(bt*2.));
    float l1=tx(vec2(gp,p.y),0,0,1,.06,.17);
    float l2=tx(p,1,0,1,-.09,.07);
    float fIn=S(0.,.8,t)*(1.-S(5.6,6.4,t));
    tm=(l1+l2)*fIn;
    ts=(tx(vec2(gp,p.y)-sh,0,0,1,.06,.17)+tx(p-sh,1,0,1,-.09,.07))*fIn;
    tcol=mix(vec3(.72,1.,.08),vec3(1.,.1,.6),step(.5,fract(bt*4.))*glAmt*10.);
  }else if((bar>=24.&&bar<28.)||(bar>=36.&&bar<44.)){
    int gi=int(mod(floor(bt),20.));
    int gr=3+(gi/4);
    int gc=gi&3;
    float pop=1.+.28*exp(-fract(bt)*9.);
    float sc=.2*pop;
    float fG=1.-.15*fract(bt);
    tm=tx(p,gr,gc,4,.0,sc)*fG;
    ts=tx(p-sh,gr,gc,4,.0,sc)*fG;
    tcol=mix(vec3(1.),vec3(.05,.95,1.),mod(floor(bt),2.));
  }else if(bar>=52.){
    float fO=S(83.2,84.4,t)*(1.-S(88.6,89.6,t));
    float scrim=fO*.62*S(.36,.08,abs(p.y))*S(.95,.35,abs(p.x));
    c*=1.-scrim;
    float l1=tx(p,0,0,1,.13,.145);
    float l2=tx(p,1,0,1,-.03,.078);
    float l3=tx(p,2,0,1,-.16,.078);
    tm=(l1+l2+l3)*fO;
    ts=(tx(p-sh,0,0,1,.13,.145)+tx(p-sh,1,0,1,-.03,.078)+tx(p-sh,2,0,1,-.16,.078))*fO;
    tcol=vec3(.9,1.,.78);
  }
  c=mix(c,vec3(0),st(ts)*.82);
  c=mix(c,tcol,st(tm));

  // fade in / out + subtle grain + gamma
  c*=S(0.,.6,t)*(1.-S(87.,89.6,t));
  O=vec4(pow(clamp(c+(fract(sin(dot(gl_FragCoord.xy+t*7.,vec2(127.1,311.7)))*43758.5)-.5)*.015,0.,1.),vec3(.45)),1);
}
