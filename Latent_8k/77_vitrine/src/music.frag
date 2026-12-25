#version 300 es
precision highp float;
// 28 bars of 4 s, each twelve ticks of 16000 samples. Every note counts its own age, so phases stay exact.
out vec4 O;
const int N[]=int[](0,99,7,10,99,12,99,7,99,5,3,99, 0,99,99,7,5,99,3,99,5,99,99,99,
  0,99,7,12,99,15,99,12,99,10,7,99, 5,99,7,3,99,99,0,99,99,-2,99,99),
 B[]=int[](0,0,-4,-2,0,3,-5,0,0,-4,-2,0,-5,0);
float hash(int n){uint u=uint(n)*747796405u+2891336453u;u=((u>>((u>>28u)+4u))^u)*277803737u;return float(u>>8)/8388608.-1.;}
float hz(int s){return 146.83*exp2(float(s)/12.);}
float bowl(float a,float f,float k){
 float y=0.,p=6.2832*f*a;
 y=sin(p+k*a*3.)*exp(-a*.35)+.5*sin(p*2.76+k*a*5.)*exp(-a*.7)+.3*sin(p*5.4-k*a*7.)*exp(-a*1.6)+.14*sin(p*8.93)*exp(-a*4.);
 return y*smoothstep(0.,.004,a);
}
float click(float a){return a<0.?0.:(sin(a*17000.)+sin(a*9100.))*exp(-a*400.)+.7*sin(a*2300.)*exp(-a*130.);}
void main(){
 int n=int(gl_FragCoord.y)*4096+int(gl_FragCoord.x),j,q=n/192000;
 float t=float(n)/48e3,a,y,f,e,x;
 bool dance=t>=64.&&t<106.;
 vec2 d=vec2(0),w=vec2(0);
 // a bowl every second bar, a low gong at the turns
 for(int i=0;i<3;i++){
  j=q/2-i;if(j<0||j>13)continue;
  a=float(n-j*384000)/48e3;f=hz(B[j]);
  vec2 v=vec2(bowl(a,f,1.),bowl(a,f,-1.))*.13+vec2(bowl(a,f*.5,-.6),bowl(a,f*.5,.6))*.1;
  a-=2.6667;if(a>0.)v+=vec2(bowl(a,f*3.,1.),bowl(a,f*3.,-1.3))*.035;
  d+=v;w+=v*.7;
 }
 for(int i=0;i<3;i++){
  a=t-float[](8.,64.,106.)[i];if(a<0.||a>14.)continue;
  y=0.;for(int m=1;m<9;m++){f=float(m);y+=sin(6.2832*a*46.*(f+.13*f*f*fract(f*.618))+2.*sin(a*f*.7))*exp(-a*(.18+.1*f))*(1.-exp(-a*(9.-f)))/sqrt(f);}
  d+=y*.11;w+=y*.08;
 }
 // plucked string: sparse at first, every tick in the dance
 for(int i=0;i<12;i++){
  j=n/16000-i;if(j<24||j>=318)continue;
  int b=j/12,k=N[(j-24)%48];
  if(j>=162&&j<192)continue;
  if(k==99){if(j<192||j%3==1)continue;k=B[b/2]+(j%2)*12;}
  a=float(n-j*16000)/48e3+.004*hash(j)-.004;if(a<0.)continue;
  f=hz(k)*(j<192?1.:j%24<12?1.:2.);
  y=0.;for(int m=1;m<11;m++){x=float(m);y+=sin(6.2832*f*a*x*(1.+.0003*x*x)+x)*sin(x*.9)/x*exp(-a*(.9+.55*x));}
  y=(y+hash(n)*.35*exp(-a*300.))*smoothstep(0.,.0012,a)*smoothstep(4.,3.6,a)*(j<192?.24:.17)*(.8+.2*hash(j+7));
  x=.35*sin(float(j)*2.1);
  d+=y*vec2(1.-x,1.+x);w+=y*.4;
 }
 // gallop on a frame drum, with a shaker of beads
 if(dance)for(int i=0;i<4;i++){
  j=n/16000-i;int k=j%12;a=float(n-j*16000)/48e3;
  if(j>=318||j<192)continue;
  e=smoothstep(192.,204.,float(j))*.6+.4;
  if(k%3!=1){
   x=k%3==0?1.:.55;
   y=sin(6.2832*(k%6==0?62.:88.)*a-5.*exp(-a*35.))*exp(-a*(k%6==0?8.:14.))+hash(n)*.2*exp(-a*90.);
   if(j%48>44)y*=1.3;
   d+=y*x*e*.36;w+=y*x*e*.07;
  }
  y=(hash(n)-hash(n-1))*exp(-a*(k%3==2?25.:50.))*.05*e;
  d+=y*vec2(.6,1.2);
 }
 // deep voices under the dance
 if(t>62.&&t<107.){
  e=smoothstep(64.,80.,t)*smoothstep(106.6,106.,t);
  a=float(n%384000)/48e3;f=hz(B[min(q/2,13)])*.5;
  for(int m=1;m<9;m++){x=float(m);y=e*.05*exp(-pow((x*f-420.-160.*sin(t*.7))/260.,2.))+e*.05/(x*x);
   vec2 v=y*sin(6.2832*f*a*x+vec2(0,x)+.25*x*sin(a*4.7))*smoothstep(0.,.3,a)*smoothstep(8.,7.7,a);d+=v;w+=v;}
 }
 // switches, and the hum of the lamps
 y=0.;for(int i=0;i<5;i++)y+=click(t-float[](5.6,6.4,57.,59.,106.)[i])*.3;
 d+=y;w+=y*.3;
 a=float(n%4800)/48e3;
 y=(sin(a*628.32)+.5*sin(a*1256.6)+.3*sin(a*3141.6))*.006*(step(5.6,t)*step(t,57.)+step(6.4,t)*step(t,59.));
 // the street outside
 for(int i=1;i<5;i++){j=n/(40*i);f=float(n%(40*i))/float(40*i);f*=f*(3.-2.*f);y+=mix(hash(j+i*9999999),hash(j+1+i*9999999),f)*.007*(1.+.8*sin(t*.5+float(i)))*(t<60.?1.:t<106.?.2:1.6);}
 d+=y;
 O=vec4(d,w)*smoothstep(112.,110.,t)*smoothstep(0.,1.5,t);
}
