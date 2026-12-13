#version 300 es
precision highp float;
precision highp sampler3D;
uniform vec4 R;
uniform sampler3D A;
uniform sampler2D B;
out vec4 O;

// time, cloud slab base and top, coverage, extinction, ice halo, lightning, tunnel, tower
float T,Y0,Y1,CV,EX,IC,FL,TW,TZ,CK,JT,FO=.14,BS=.09;
int S;
// sun direction and colour, shadow cache centre, camera, balloon position and axes, lightning position
vec3 L,LC,SC,ro,P,BX,BZ,LP;

float sat(float x){return clamp(x,0.,1.);}

// 2D distance to the centre line of the digits "50"
float K(vec2 p){
 vec2 q=p-vec2(.47,0);
 float d=abs(length(vec2(q.x,q.y-clamp(q.y,-.17,.17)))-.28);
 q=p+vec2(.55,-.45);
 d=min(d,min(length(q-vec2(clamp(q.x,0.,.4),0)),length(q-vec2(0,clamp(q.y,-.38,0.)))));
 q=p+vec2(.37,.16);
 q.y=abs(q.y);
 return min(d,atan(q.y,q.x)<2.3?abs(length(q)-.27):length(q-vec2(-.18,.2)));
}
// the foil balloon, in units of its own height
float G(vec3 p){
 p=vec3(dot(p,BX),p.y,dot(p,BZ))/BS;
 return (length(vec2(K(p.xy),p.z))-.115)*BS;
}

// cloud density 0..1 at p, l = mip level (above 0: no detail erosion)
float D(vec3 p,float l){
 float h=(p.y-Y0)/(Y1-Y0);
 if(h<0.||h>1.)return 0.;
 // the large-scale lookup sets the coverage and warps the next one, so that the 10 km tile never shows
 vec4 n=textureLod(A,p.xzy*.013,0.);
 float w=n.b,c=CV+.5*(w-.5);
 n=textureLod(A,p*vec3(.1,.07,.1)+vec3(n.a,0,n.g)*.25,l);
 // tower: a storm cell with an anvil among the cumulus; clearing: a canyon of free air along the balloon's path
 c-=FO*h*(Y1-Y0);
 if(TW>0.)c=max(c,.85-.12*(length(p.xz-P.xz-vec2(0,TZ))-10.*smoothstep(.8,.95,h))-.3*h+.5*(n.a-.5));
 c*=sat(1.-CK+CK*abs(p.x-P.x+n.a*2.-1.)*.8);
 c=max(c,.01);
 float d=(n.r+1.-n.g)/(2.-n.g)*sat(h*8.)*sat(4.-4.*h);
 d=sat((d-1.+c)/c);
 if(l<.5&&d>0.){
  float e=1.-textureLod(A,p.zxy*.61,0.).g*.75-textureLod(A,p.yzx*3.1,0.).g*.25;
  d=sat((d-e*.35)/(1.-e*.35));
 }
 return sat(d*3.);
}

// optical depth (in density*km) from p to the sun: the cache gives it at four levels of the slab, a short march
// covers the way up to one of the next two (chosen by dither, which hides the seams); plus the balloon's shadow
float SV(vec3 p,float a){
 float h=(p.y-Y0)/(Y1-Y0),s=dot(P-p,BZ)/dot(L,BZ);
 vec3 q=p+L*s-P;
 s=S>12&&s>0.&&K(vec2(dot(q,BX),q.y)/BS)<.115?9.:0.;
 if(h>=1.)return s;
 vec4 c=textureLod(B,(p.xz-L.xz*(p.y-Y0)/L.y-SC.xz)/64.+.5,0.);
 if(h<=0.)return s+c.w;
 float k=max(floor(4.-h*4.-JT),0.),x=(1.-k/4.-h)*(Y1-Y0)/L.y;
 s+=vec4(0,c.xyz)[int(k)];
 if(a>0.)for(int i=0;i<5;i++){
  float f=float(i)*.2+.1;
  s+=D(p+L*x*f*f,max(1.,log2(x*f*5.)))*x*f*.4;
 }
 return s;
}

// sea surface height: three wave scales in rotated frames, filtered with distance (l)
float H(vec2 p,float l){
 return textureLod(A,vec3(p*.37+T*.01,T*.02),l-4.).a*.5
  +textureLod(A,vec3(p*mat2(.8,.6,-.6,.8)*1.9-T*.03,T*.05),l-2.).g*.3
  +textureLod(A,vec3(p*mat2(.6,-.8,.8,.6)*7.3+T*.05,T*.1),l).g*.2;
}

vec3 sky(vec3 d){
 float m=dot(d,L),y=abs(d.y),th=acos(clamp(m,-1.,1.)),dy=d.y-L.y,ax=dot(d,normalize(vec3(L.z,0,-L.x)));
 vec3 n=LC/max(LC.x,.01),
 c=mix(mix(vec3(.3,.45,.7),n,(.8+.4*m)*(1.-n.z)*(1.-n.z)),vec3(.04,.12,.38),sat(pow(y,.4)))*min(LC.x*.1,1.),
 x=th-.38-vec3(0,.008,.016),
 hl=smoothstep(0.,.008,x)*exp(-x*16.)+.3*smoothstep(0.,.02,x-.42)*exp(-x*9.+3.8);
 c+=n*(.1*pow(sat(m),8.)+.5*pow(sat(m),300.));
 // cirrus: a high sheet of stretched noise, brightest towards the sun
 vec2 q=d.xz/(y+.15);
 c+=n*min(LC.x*.1,1.)*(.4+.2*pow(sat(m),4.))*smoothstep(0.,.2,d.y)
  *smoothstep(.42,.62,textureLod(A,vec3(q*.05+T*.001,.2),0.).b)*textureLod(A,vec3(q.x*.22+q.y*.04,q.y*.035-q.x*.02,.6),0.).a;
 // stars at night
 x=d*250.;
 if(LC.x<1.)c+=step(.997,fract(sin(dot(floor(x),vec3(12.9,78.2,37.7)))*43758.5))*exp(-dot(fract(x)-.5,fract(x)-.5)*30.);
 // ice optics: 22 and 46 degree halos, sun dogs, parhelic circle, pillar, upper tangent arc
 c+=IC*n*step(0.,m)*(hl*(.2+2.5*exp(-dy*dy*900.))
  +.05*exp(-dy*dy*9e3)
  +.5*exp(-ax*ax*2e3-abs(dy)*5.)
  +.25*exp(-pow((dy-.38-1.5*ax*ax)/.014,2.)-ax*ax*25.));
 return c+LC*12.*smoothstep(.99985,.99995,m);
}

void main(){
 T=R.z;
 S=int(T/5.);
 float lt=T-float(S)*5.,
 el=float[20](.5,.5,.45,.35,.35,.35,.3,.3,.3,.3,.3,.3,.16,.3,.12,.1,.08,.4,.4,.4)[S],
 a=float[20](3.1,3.5,2.6,1.2,3.3,3.3,3.14,2.6,3.3,2.4,1.3,.3,3.14,0.,3.6,.8,3.,3.2,3.,3.)[S]+.1*lt+(S==4||S==5||S==8?1.3*step(2.5,lt):0.),
 e=float[20](.3,-.5,-.8,.1,.1,1.5,-.3,.1,-.2,-.1,-.12,-.7,.1,.5,.3,-.2,-.6,-.3,.2,.2)[S],
 r=float[20](1.,.35,.5,.6,.5,3.,.4,7.,.6,3.,9.,.5,.8,.6,.9,.5,.6,.8,2.,2.)[S];
 L=normalize(vec3(.3,sin(el),cos(el)));
 LC=14.*exp(-vec3(.03,.1,.22)*.02/(L.y*L.y*L.y+.002));
 Y0=1.2;Y1=4.4;CV=.46;EX=14.;CK=1.;
 P=vec3(0,float[20](-5.,.5,.9,2.4,2.,2.8,1.8,3.,.7,2.5,4.,4.,3.4,2.4,2.9,3.,3.1,3.4,3.4,3.4)[S]+(S==11?.25:.03)*lt,T*.25);
 if(S<2)CK=0.,CV=.51,Y1=3.,EX=22.;
 if(S>6&&S<12)TW=1.,CK=0.,Y1=10.,EX=22.,TZ=float[5](9.,0.,7.,-9.,-5.5)[S-7],FL=exp(-fract(T*1.6)*9.)*step(.5,fract(floor(T*1.6)*.37));
 if(S>11)CK=0.,Y0=.8,Y1=2.6,CV=.85,FO=.33;
 if(S>13)LC*=2.5;
 if(S==12)IC=1.;
 if(S>16)IC=.5,LC=vec3(.5,.7,1)*1.5;
 vec3 ta=P+vec3(0,S==12?.42:S>17?-.6:0.,S==10?TZ:0.);
 ro=ta+r*vec3(sin(a),e,cos(a));
 if(S==0)ro=vec3(0,.25,T*.1),ta=ro+vec3(L.x,.35,L.z);
 if(S==13)ro=P+L*.5+vec3(.2,.1,0),ta=ro-L+vec3(-.1,0,0);
 LP=P+vec3(sin(floor(T*1.6))*2.,0,TZ+cos(floor(T*1.6)*5.));
 vec3 f=normalize(ta-ro),rr=normalize(cross(vec3(0,1,0),f)),u=cross(f,rr);
 BZ=normalize(vec3(ro.x-P.x,0,ro.z-P.z)+.3*sin(T*vec3(.7,0,.9)));
 BX=vec3(-BZ.z,0,BZ.x);
 SC=ro+f*16.-L*8.;

 if(R.w<.5){
  // sun shadow cache: optical depth at four levels of the slab
  vec2 q=(gl_FragCoord.xy/2048.-.5)*64.+SC.xz;
  float s=(Y1-Y0)/L.y/96.,a=0.;
  vec4 o;
  for(int i=0;i<96;i++){
   a+=s*D(vec3(q.x,Y0,q.y)+L*s*(95.5-float(i)),max(1.,1.+log2(s*13.)));
   o[i/24]=a;
  }
  O=o;
  return;
 }

 vec3 c,p,d,cs;
 float tm=0.,t,m;
 // background and solids, four rays per pixel
 for(int k=0;k<4;k++){
  vec2 v=(gl_FragCoord.xy*2.+vec2(k%2,k/2)-.5+vec2(k/2,1-k%2)*.5-R.xy)/R.y;
  d=normalize(f*1.7+rr*v.x+u*v.y);
  cs=sky(d);
  float tk=90.;
  if(d.y<0.){
   // sea: wave normal, Fresnel reflection of sky and cloud base, glitter, cloud shadows
   tk=min(tk,-ro.y/d.y);
   p=ro+d*tk;
   float l=log2(tk)-log2(-d.y)*.5,h=H(p.xz,l),sh=exp(-SV(p,0.)*EX);
   vec3 nn=normalize(vec3(h-H(p.xz+vec2(.004,0),l),.25,h-H(p.xz+vec2(0,.004),l))),rf=reflect(d,nn);
   rf.y=abs(rf.y);
   cs=mix(vec3(.0006,.003,.006)*LC.y*(.2+sh*(.5+h)),
    mix(sky(rf),vec3(.1,.12,.16)*min(LC.x*.1,1.),sat(4.*D(p+rf*(Y0+.4)/max(rf.y,.05),2.))),
    .02+.98*pow(1.-max(dot(-d,nn),0.),5.))
    +LC*sh*pow(max(dot(rf,L),0.),900.)*4.;
   cs=mix(sky(vec3(d.x,0,d.z)),cs,exp(-tk*.03));
  }
  // the gold 50
  t=dot(P-ro,d);
  if(S>12&&length(P-ro-d*t)<BS*1.1){
   t-=BS*1.1;
   for(int i=0;i<50&&t<tk;i++){
    m=G(ro+d*t-P);
    if(m<1e-4){
     vec3 n=vec3(0);
     for(int j=0;j<4;j++){
      vec3 o=vec3(j%2*2-1,j/2*2-1,(j+1)/2%2*2-1)*.57;
      n+=o*G(ro+d*t-P+o*2e-4);
     }
     n=normalize(n);
     vec3 rf=reflect(d,n);
     cs=vec3(1,.65,.2)*(sky(rf)*(.5+.5*smoothstep(-.3,.3,rf.y))*(1.+pow(1.+dot(d,n),3.))
      +LC*(.03+.1*max(dot(n,L),0.))+FL);
     tk=t;
     break;
    }
    t+=m;
   }
  }
  // 49 round balloons
  if(S>13)for(int i=0;i<49;i++){
   vec3 h=fract(sin(float(i+1)*vec3(12.9,78.2,37.7))*43758.5),
   o=P+vec3(h.x-.5,max(T-70.-float(i)*.3125,0.)*(.07+.03*h.y)-.8,h.z-.5)*vec3(.9,1,.9)-ro;
   float b=dot(o,d),q=b*b-dot(o,o)+6e-4;
   if(q>0.&&b-sqrt(q)>0.&&b-sqrt(q)<tk){
    tk=b-sqrt(q);
    vec3 n=normalize(d*tk-o);
    h=.55+.45*cos(6.28*(h.x*3.+vec3(0,.33,.67)));
    cs=h*h*(LC*(.25*max(dot(n,L),0.)+.08+.3*pow(sat(dot(d,L)),3.))+.1)+LC*.5*pow(max(dot(reflect(d,n),L),0.),40.);
   }
  }
  c+=cs*.25;
  tm+=tk*.25;
 }

 // clouds and air
 m=dot(d,L);
 // diffraction rings in thin cloud: the corona (aureole) around the sun, and the glory around the anti-solar point in shot 13
 float th=acos(clamp(S==13?-m:m,-1.,1.));
 vec3 ph,amb=vec3(.42,.5,.68)*.45*min(LC.x*.1,1.),sc=vec3(0),
 gy=exp(-th*14.)*(.5+.5*cos(th*vec3(45,54,65)))*.7;
 // phase functions of three scattering orders
 for(int i=0;i<3;i++){
  float g=.75*pow(.5,float(i)),k=1.+g*g-2.*g*m;
  ph[i]=pow(.55,float(i))*(1.-g*g)/(k*sqrt(k))*.08;
 }
 float tr=1.,j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))+T*7.);
 t=0.;
 for(int i=0;i<600&&t<tm&&tr>1e-3;i++){
  float ds=max(.02,t*.011);
  p=ro+d*(t+ds*j);
  JT=fract(j+float(i)*.618);
  float a=D(p,0.),h=sat((p.y-Y0)/(Y1-Y0)),
  tau=SV(p,a)*EX,
  // haze, and under the storm a veil of rain that only takes light away
  hz=.05*exp(-p.y*.8),
  rn=TW*.35*sat(1.-length(p.xz-P.xz-vec2(0,TZ))*.2)*sat((Y0+.4-p.y)*3.)*textureLod(A,vec3(p.xz*.2+p.y*.07,.5),0.).g,
  e=a*EX+hz+rn;
  vec3 s=LC*(a*EX*(dot(ph,exp(-tau*vec3(1,.3,.08)))+gy*exp(-tau))+hz*(ph.x*.2+ph.y)*exp(-tau))
   +amb*(a*EX*(.2+.8*h)*.5+(hz+rn)*.3);
  if(FL>0.){
   // lightning: a jagged line of light inside the cloud
   vec2 q=p.xz-LP.xz,w=q-(textureLod(A,vec3(p.y*.9,floor(T*1.6)*.37,.5),0.).ba-.5)*.7;
   s+=FL*vec3(.6,.7,1)*(step(p.y,3.)*.004/(dot(w,w)+2e-5)+e*5./(1.+dot(q,q)*2.));
  }
  sc+=tr*s*(1.-exp(-e*ds))/e;
  tr*=exp(-e*ds);
  t+=ds;
 }
 c=c*max(tr-1e-3,0.)+sc;
 // rainbow in the rain behind the storm
 if(S>8&&S<12){
  vec3 x=acos(clamp(-m,-1.,1.))-.74+vec3(0,.013,.026);
  c=c*(1.-.12*smoothstep(0.,.03,x.x)*smoothstep(.16,.13,x.x))+LC*(.02*exp(-x*x*3600.)+.006*exp(-pow(x.zyx-.17,vec3(2))*2500.));
 }
 O=vec4(clamp(c,0.,60.),tr);
}
