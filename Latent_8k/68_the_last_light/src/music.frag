#version 300 es
precision highp float;precision highp int;
out vec4 O;
const float P=6.2831853;
float t;
const int R[8]=int[](50,46,53,48,50,45,47,43);
// Two four-bar minor phrases, a major variation and the answering bell.
const int C[39]=int[](69,74,76,74,0,77,72,69,0,67,0,76,
 77,76,74,70,0,0,69,72,77,76,0,0,
 69,74,78,76,0,73,74,71,78,71,74,0,74,78,81);
const int A[8]=int[](0,1,2,3,4,3,2,1);
const float TH[4]=float[](61.,66.5,71.,74.5);
float f(float m){return 440.*exp2((m-69.)/12.);}
float h(float n){return fract(sin(n*78.233+.7)*43758.545);}
float vn(float x){float i=floor(x),u=fract(x);return mix(h(i),h(i+1.),u*u*(3.-2.*u))*2.-1.;}
float r(uint x){x^=x>>16;x*=2146121005u;x^=x>>15;x*=2221713035u;x^=x>>16;return float(x)/2147483648.-1.;}
float rt(float b){return float(R[int(mod(b==38.||b==39.?b-2.:b,4.))+(b>37.?4:0)]);}
float th(float b){float q=mod(b,4.);return b==38.?4.:b>37.?(q==2.?3.:4.):(q==0.?3.:4.);}
float ct(float b,int j){float o=float(j/3)*12.;j%=3;return rt(b)+o+(j==1?th(b):j==2?7.:0.);}
float pn(float m,float d){float w=P*f(m)*d;return(sin(w)+.21*sin(2.*w)*exp(-d*4.)+.06*sin(3.*w)*exp(-d*7.))*exp(-d*1.66)*smoothstep(0.,.024,d)*(1.-smoothstep(2.8,3.75,d));}
float bl(float m,float d){float w=P*f(m)*d;return(sin(w)+.25*sin(3.*w)*exp(-d*2.)+.1*sin(5.*w)*exp(-d*4.))*exp(-d*.8)*min(d*200.,1.)*(1.-smoothstep(2.6,3.75,d));}
float sw(float m,float d,float c){float F=f(m),w=P*F*d+.3*sin(P*5.*t+m),a=0.;
 for(float k=1.;k<9.;k++){float x=k*F;a+=sin(k*w)*(c>0.?exp(-pow(abs(x-700.)/250.,2.))+.6*exp(-pow(abs(x-1150.)/300.,2.))+.1/k:1./k/(1.+x/1200.));}return a;}
void main(){
 float s=floor(gl_FragCoord.x)+4096.*floor(gl_FragCoord.y);t=s/48000.;uint u=uint(s);
 vec2 D=vec2(0),W=D;
 float dis=smoothstep(77.5,90.,t)*(1.-smoothstep(90.,94.,t)),B=floor(t/2.5),gt=mix(1.,smoothstep(dis-.2,dis+.2,vn(t*5.)*.5+.5),dis);
 float gs=smoothstep(0.,10.,t)*(.3+.3*smoothstep(15.,35.,t)+.4*smoothstep(50.,65.,t))*(1.-smoothstep(80.,90.,t))*gt+1.4*smoothstep(95.5,101.,t)*(1.-smoothstep(123.,128.,t)),gc=smoothstep(99.,104.,t)*(1.-smoothstep(122.,127.,t));
 if(gs+gc>0.)for(float k=0.;k<2.;k++){float b=B-k,d=t-b*2.5,e=smoothstep(0.,.8,d)*(1.-smoothstep(2.5,3.3,d));
  for(int j=0;j<5;j++){float m=ct(b,j)+12.-dis*.009*vn(t*.5+float(j)),p=.15+.17*float(j);
   vec2 v=(gs*sw(m,d,0.)+(gc>0.?gc*sw(m,d,1.)*1.2:0.))*e*vec2(1.-p,p)*.05;D+=v;W+=v*1.2;}
  D+=gs*e*sw(rt(b)-12.,d,0.)*.07;}
 float ga=(smoothstep(16.,20.,t)*(1.-.4*smoothstep(40.,50.,t)+.5*smoothstep(55.,60.,t))*(1.-smoothstep(76.,79.,t))+smoothstep(100.,102.,t)*(1.-smoothstep(121.,125.,t)))*gt;
 for(float k=0.;k<3.;k++){float j=floor(t/.15625)-k,d=t-j*.15625,b=floor(j/16.),w=P*f(ct(b,A[int(mod(j,8.))])+24.)*d;
  float v=sin(w+.6*sin(w))*exp(-d*9.)*min(d*300.,1.)*ga*.055,p=.3*sin(j);D+=v*vec2(.5+p,.5-p);W+=v*1.5;}
 float gd=smoothstep(57.,58.,t)*(1.-smoothstep(76.,77.5,t))+smoothstep(99.5,100.,t)*(1.-smoothstep(123.,125.,t)),dd=mod(t,.625),q=mod(floor(t/.625),4.);
 float kd=sin(P*(42.*dd+5.*(1.-exp(-dd*30.))))*exp(-dd*5.)*min(dd*400.,1.)*(1.-smoothstep(.5,.625,dd))*(q==0.?1.:q==2.?.7:.45)*gd*.5;
 D+=kd;W+=kd*.3;
 float gr=smoothstep(55.,62.,t)*(1.-smoothstep(78.,86.,t));
 D+=vec2(r(u)-r(u-1u),r(u+99999u)-r(u+99998u))*gr*.03;
 for(int i=0;i<4;i++){float x=t-TH[i];if(x>0.&&t<89.){float v=exp(-x*.8)*min(x*6.,1.)*(vn(t*90.)+.6*vn(t*31.))*.35*(1.-dis);D+=v;W+=v;}}
 float x=t-77.5;if(x>0.&&x<11.){vec2 v=(sin(P*(35.*x+4.*(1.-exp(-x*20.))))*exp(-x*1.5)+vec2(r(u),r(u+5u))*exp(-x*2.5)*.5)*min(x*500.,1.)*.55;D+=v;W+=v*.8;}
 float N=floor(t/.625);
 for(float k=0.;k<6.;k++){float j=N-k,d=t-j*.625,b=floor(j/4.),q=mod(j,4.),T=j*.625;if(j<0.)continue;int i=int(q);
  bool c=mod(b,2.)<1.;
  int bar=int(b);
  int phrase=bar==38?12:bar==36?0:bar>=40?8+bar%4:bar%8;
  if(phrase==1&&i==2)continue;
  if(i==3){if(phrase!=1)continue;i=2;}
  float m=float(C[3*phrase+i]);
  if(m==0.||bar==37||bar==39)continue;
  if(bar<36&&i==1&&bar%8==4)continue;
  float g=T<77.5?1.:T<90.?step((T-77.5)/12.5,h(j)):(T<92.5||T>99.)?1.:0.;
  vec2 v=vec2(0);
  if(T>=95.&&T<97.5)v=bl(float(C[i+36]),d)*vec2(.22,.39);
  else if(T>=125.&&!c)v=vec2(.45,.35)*sw(m-24.,d,0.)*smoothstep(0.,.15,d)*exp(-d*.6)*(1.-smoothstep(1.6,2.5,d))*.22;
  else v=pn(m,d)*vec2(.212,.174)*g;
  if(T>=100.&&T<125.)v+=sw(m,d,0.)*smoothstep(0.,.1,d)*(1.-smoothstep(1.5,2.5,d))*vec2(.063,.078);
  v*=1.-.103*q+.09*sin(j*3.71);
  D+=v;W+=v*(T>89.&&T<100.?1.45:.84);}
 float fo=(1.-smoothstep(138.5,140.,t));
 O=vec4(D*fo,W*fo*.5);
}
