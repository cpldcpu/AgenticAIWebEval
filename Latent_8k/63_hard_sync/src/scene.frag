#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;

float bt,bar,kk,kOn,tG,glA;
int w,mat;
vec3 glC,roG;

float hs(float p){return fract(sin(p*127.1)*43758.5453);}
mat2 rt(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float box(vec3 p,vec3 b){vec3 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);}

// W0: high-contrast dark gunmetal neon tunnel with carved ribs & sharp acid rings
float w0(vec3 p){
  vec2 sw=vec2(sin(p.z*.16)*.55,cos(p.z*.12)*.38);
  p.xy-=sw;
  float ang=atan(p.y,p.x);
  float r=length(p.xy);
  float zc=mod(p.z,2.)-1.;
  // inverted octagonal-fluted cylinder wall
  float wall=2.35-r+.14*cos(ang*8.)+.06*cos(p.z*3.14159);
  // sharp recessed panel seams along wall
  float seam=smoothstep(.04,.08,abs(sin(ang*4.)))*smoothstep(.04,.08,abs(zc));
  wall+=.08*(1.-seam);
  // protruding ring ribs
  float ring=length(vec2(r-2.02,zc))-.095;
  // razor-thin neon laser rings moving down the tunnel
  float lz=mod(p.z+bt*.8,3.2)-1.6;
  float emRing=length(vec2(r-1.88,lz))-.028;
  float id=floor(p.z*.5);
  float lit=step(.62,fract(id*.25-bt*.25));
  float d=min(wall,min(ring,emRing));
  mat=emRing<min(wall,ring)?8:(ring<wall?1:0);
  // controlled glow so dark ribs & black recesses stay sharp
  glC+=vec3(.72,1.,.06)*.0012/(emRing*emRing+.018)*(.55+kk*1.1)*(.45+.7*lit);
  glA+=.0014/(emRing*emRing+.025)*(.4+kk*.9);
  return d;
}

// W1: bold architectural KIFS cathedral with clean dark crevices & glowing corridor frames
float w1(vec3 p){
  vec2 sw=vec2(sin(p.z*.2)*.55,cos(p.z*.15)*.4);
  vec3 c=p;
  c.xy-=sw;
  float corr=length(c.xy)-1.35;
  vec3 q=p;
  q.xy-=sw;
  q.z=mod(q.z+2.5,5.)-2.5;
  q.xy=abs(q.xy)-vec2(2.6,2.3);
  float s=1.;
  float t1=.48+.2*sin(tG*.33);
  float t2=.36+.16*cos(tG*.27);
  for(int i=0;i<5;i++){
    q=abs(q)-vec3(.65,.72,.55);
    q.xy*=rt(t1);
    q.yz*=rt(t2);
    float k=1.55;
    q=q*k-vec3(.92,.65,.82);
    s*=k;
  }
  float fr=box(q,vec3(.95,.72,1.25))/s;
  // full glowing corridor rings framing the flight path
  float az=mod(p.z+1.25,5.)-2.5;
  float arch=length(vec2(length(c.xy)-1.55,az))-.08;
  float fC=max(fr,-corr);
  float d=min(fC,arch);
  d=max(d,.65-length(p-roG));
  mat=arch<fC?9:2;
  float flip=mod(floor(bar*.5),2.);
  vec3 c1=mix(vec3(1.,.1,.6),vec3(.05,.95,1.),flip);
  vec3 c2=mix(vec3(.05,.95,1.),vec3(.72,1.,.06),flip);
  glC+=mix(c1,c2,clamp(length(q)*.15,0.,1.))*.00025/(arch*arch+.045)*(.55+kk*.9);
  return d;
}

// W2: classic demoscene chrome twister rebuilt in 3D
float w2(vec3 p){
  float tw=p.y*(.95+.55*sin(tG*.8))+tG*2.4;
  vec3 q=p;
  q.xz*=rt(tw);
  float col=box(q,vec3(.82,99.,.82))-.08;
  col=max(col,-(length(q.xz)-.52-.28*cos(atan(q.z,q.x)*4.)));
  // flanking thin orbit rings
  vec3 r1=p;r1.y=mod(p.y+tG*1.4,2.4)-1.2;
  float rg=length(vec2(length(r1.xz)-1.55,r1.y))-.05;
  // background cylinder pillars
  vec3 bq=p;bq.xz=abs(bq.xz)-vec2(3.6,3.6);
  float pil=length(bq.xz)-.28;
  float d=min(col,min(rg,pil));
  mat=rg<col?4:(pil<col?5:3);
  glC+=vec3(1.,.12,.2)*.007/(rg*rg+.025)*(.6+.6*sin(p.y*2.-tG*5.));
  return d;
}

// W3: cube city flyover with safe cell-boundary stepping (zero slice tears!)
float w3(vec3 p){
  float cs=2.2;
  vec2 id=floor(p.xz/cs);
  vec2 qz=mod(p.xz,cs)-cs*.5;
  float h=hs(id.x*13.7+id.y*57.3);
  // keep a dramatic central canyon low along z=0..ish lane or cap heights cleanly
  float hgt=.55+h*2.9*(.68+.45*kk*step(.42,fract(h*7.+floor(bar)*.3)));
  vec3 b=vec3(qz.x,p.y-hgt*.5,qz.y);
  float bd=box(b,vec3(.74,hgt*.5,.74))-.035;
  // bound step to current cell edge so rays never tunnel through taller neighbors
  float cellB=min(cs*.5-abs(qz.x),cs*.5-abs(qz.y))+.09;
  bd=min(bd,cellB);
  float fl=p.y+.05;
  float d=min(bd,fl);
  mat=fl<bd?7:6;
  // sharp edge glow near top roof perimeter
  float roof=abs(p.y-hgt)+max(abs(qz.x)-.74,abs(qz.y)-.74);
  glC+=mix(vec3(.55,.2,1.),vec3(.1,.95,1.),step(.6,h))*.0022/(roof*roof+.04)*(.4+kk*1.1);
  return d;
}

float map(vec3 p){
  return w==0?w0(p):(w==1?w1(p):(w==2?w2(p):w3(p)));
}

vec3 calcN(vec3 p){
  vec2 e=vec2(1.,-1.)*.0025;
  return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));
}

void main(){
  vec2 u=(gl_FragCoord.xy-.5*R.xy)/R.y;
  float t=R.z;tG=t;
  bt=t*2.5;
  bar=floor(t/1.6);
  kOn=step(4.,bar)*(1.-step(24.,bar))+step(28.,bar)*(1.-step(54.,bar));
  kk=exp(-fract(bt)*6.)*kOn;

  // timeline world selection
  if(bar<16.)w=0;
  else if(bar<20.)w=1;
  else if(bar<24.)w=3;
  else if(bar<28.)w=2;
  else if(bar<44.)w=int[4](0,1,3,2)[int(mod(bar,4.))];
  else if(bar<52.)w=int(mod(floor(bt*.5),2.))==0?1:0;
  else w=3;

  // camera setup seeded by bar index
  float bh=hs(bar+3.1);
  float bh2=hs(bar*1.7+9.2);
  vec3 ro=vec3(0),rd;
  float roll=0.,fov=1.15;

  if(w==0){
    float spd=bar<4.?2.8:(bar<8.?6.5:11.5);
    float zc=t*spd;
    vec2 sw=vec2(sin(zc*.16)*.55,cos(zc*.12)*.38);
    ro=vec3(sw.x+(bh-.5)*.22,sw.y+(bh2-.5)*.22,zc);
    roll=(mod(bar,2.)<.5?1.:-1.)*(bar<4.?.15:.35+.45*sin(t*.45+bh*6.));
    vec3 ta=vec3(sin((zc+3.5)*.16)*.55,cos((zc+3.5)*.12)*.38,zc+3.5);
    vec3 fw=normalize(ta-ro),ri=normalize(cross(fw,vec3(0,1,0))),up=cross(ri,fw);
    rd=normalize(u.x*ri+u.y*up+fov*fw);
    rd.xy*=rt(roll);
  }else if(w==1){
    float zc=t*2.6+bh*6.;
    vec2 sw=vec2(sin(zc*.2)*.55,cos(zc*.15)*.4);
    ro=vec3(sw.x+sin(t*.5+bh*3.)*.22,sw.y+cos(t*.4+bh2*3.)*.22,zc);
    vec3 ta=vec3(sin((zc+3.2)*.2)*.55,cos((zc+3.2)*.15)*.4,zc+3.2);
    vec3 fw=normalize(ta-ro),ri=normalize(cross(fw,vec3(0,1,0))),up=cross(ri,fw);
    fov=.95+.12*kk;
    rd=normalize(u.x*ri+u.y*up+fov*fw);
    rd.xy*=rt(sin(t*.31+bh*4.)*.55);
  }else if(w==2){
    float ang=t*.45+bh*6.28;
    float dist=bar<28.?4.2:3.4+bh2*1.4;
    ro=vec3(sin(ang)*dist,sin(t*.3)*.6,cos(ang)*dist);
    vec3 ta=vec3(0,0,0);
    vec3 fw=normalize(ta-ro),ri=normalize(cross(fw,vec3(0,1,0))),up=cross(ri,fw);
    rd=normalize(u.x*ri+u.y*up+1.25*fw);
    rd.xy*=rt((bh-.5)*.6);
  }else{
    float pull=bar>=52.?clamp((t-83.2)/6.4,0.,1.):0.;
    // fly above the skyline with dramatic angle
    ro=vec3(t*3.2+bh*10.,4.8+pull*8.5+sin(t*.5)*.6,t*2.4+bh2*8.);
    vec3 ta=ro+vec3(4.5,-1.6-pull*.8,3.2);
    vec3 fw=normalize(ta-ro),ri=normalize(cross(fw,vec3(0,1,0))),up=cross(ri,fw);
    rd=normalize(u.x*ri+u.y*up+1.1*fw);
    rd.xy*=rt(bar>=52.?0.:(bh-.5)*.32);
  }
  roG=ro;

  // raymarch
  glC=vec3(0);glA=0.;
  float dT=0.,hit=0.;
  int mH=0;
  for(int i=0;i<90;i++){
    vec3 p=ro+rd*dT;
    float d=map(p);
    if(d<.003){hit=1.;mH=mat;break;}
    dT+=d*(w==1?.78:.86);
    if(dT>42.)break;
  }

  vec3 col=vec3(0);
  float em=0.;

  if(hit>.5){
    vec3 p=ro+rd*dT;
    vec3 svC=glC;float svA=glA;
    vec3 n=calcN(p);
    float ao=clamp((map(p+n*.14)/.14+map(p+n*.42)/.42)*.5,0.,1.);
    glC=svC;glA=svA;

    vec3 ld=normalize(vec3(.5,.8,-.6));
    float diff=max(dot(n,ld),0.);
    vec3 rfl=reflect(rd,n);
    float spec=pow(max(dot(rfl,ld),0.),28.);
    float fres=pow(1.-max(dot(-rd,n),0.),3.);

    if(w==0){
      float id=floor(p.z*.5);
      float lit=step(.62,fract(id*.25-bt*.25));
      if(mH==8){
        // razor-thin bright acid laser ring
        col=vec3(.78,1.,.12)*(1.3+2.2*kk)*(.5+.8*lit);
        em=1.;
      }else if(mH==1){
        // dark gunmetal rib ring with crisp acid rim
        col=vec3(.04,.06,.05)*ao+vec3(.75,1.,.2)*spec*.9+vec3(.35,.65,.04)*fres*(.4+kk);
        em=spec*.6+fres*.25*kk;
      }else{
        // dark fluted tunnel wall with high-contrast seams & moving chevron pulse
        float zc=mod(p.z,2.)-1.;
        float ang=atan(p.y,p.x);
        float panel=smoothstep(.92,.98,abs(sin(ang*4.)))+smoothstep(.93,.98,abs(zc));
        float pulse=smoothstep(.9,.98,sin(p.z*1.5708+bt*3.14159));
        col=vec3(.012,.02,.018)*ao+vec3(.035,.065,.045)*diff+vec3(.4,.65,.1)*spec*.45;
        col+=panel*vec3(.5,.9,.06)*(.25+.65*kk)+pulse*vec3(.75,1.,.1)*.5*kk;
        em=pulse*.4*kk+panel*.3;
      }
    }else if(w==1){
      float flip=mod(floor(bar*.5),2.);
      vec3 c1=mix(vec3(1.,.1,.6),vec3(.05,.95,1.),flip);
      vec3 c2=mix(vec3(.05,.95,1.),vec3(.72,1.,.06),flip);
      if(mH==9){
        col=mix(c2,vec3(1.),.3)*(.9+1.3*kk);
        em=.85;
      }else{
        col=vec3(.012,.008,.025)*ao+mix(c1,c2,fres)*(.06+.52*diff)*ao+mix(c2,vec3(1.),.35)*fres*.85+vec3(1.)*spec*1.2;
        em=fres*.45+spec*.5;
      }
    }else if(w==2){
      vec3 env=mix(vec3(.05,.02,.08),vec3(.95,.15,.25),smoothstep(.1,.85,sin(rfl.y*5.+rfl.x*3.)*.5+.5));
      env+=vec3(1.)*smoothstep(.75,.98,abs(sin(rfl.y*12.+t*2.)));
      if(mH==3){
        col=env*(.85+.45*fres)*ao+vec3(1.)*spec;
        em=clamp(dot(env,vec3(.33))-.55,0.,1.);
      }else if(mH==4){
        col=vec3(1.,.12,.22)*(1.2+kk*1.2);
        em=.95;
      }else{
        col=vec3(.08,.08,.12)*ao+env*.35;
      }
    }else{
      if(mH==7){
        vec2 g=abs(fract(p.xz/2.2)-.5);
        float ln=smoothstep(.45,.49,max(g.x,g.y));
        col=vec3(.015,.01,.04)+vec3(.55,.18,1.)*ln*(.85+kk*1.4);
        em=ln*.75;
      }else{
        vec2 id=floor(p.xz/2.2);
        float h=hs(id.x*13.7+id.y*57.3);
        float win=smoothstep(.42,.48,abs(fract(p.y*1.5)-.5))*smoothstep(.18,.48,abs(fract(p.x*1.5+p.z*1.5)-.5));
        float edge=smoothstep(.68,.73,max(abs(mod(p.x,2.2)-1.1),abs(mod(p.z,2.2)-1.1)));
        vec3 accent=mix(vec3(.55,.18,1.),vec3(.05,.95,1.),step(.5,h));
        col=vec3(.012,.012,.035)*ao+accent*diff*.14+vec3(1.)*spec*.8+accent*(edge*.65+win*.6)*(.45+kk);
        em=edge*.45+win*.4+spec*.25;
      }
    }
  }

  // fog to black + carefully scaled volumetric glow
  float fog=exp(-dT*(w==0?.06:(w==1?.09:.042)));
  col=mix(vec3(0),col,fog);
  vec3 glow=glC*(w==1?.38:(w==0?.55:.4))+vec3(.72,1.,.06)*glA*.35;
  col+=glow*(w==0?(bar<4.?.3:1.):1.);
  if(bar<4.)col*=.28+.3*smoothstep(0.,6.4,t);

  O=vec4(clamp(col,0.,4.),clamp(em+dot(glow,vec3(.33))*.4,0.,1.));
}
