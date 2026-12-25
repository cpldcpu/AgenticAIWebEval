#version 300 es
precision highp float;
// Every pitch is a whole-number harmonic of 48000/1100 = 43.6 Hz, like the notes of an alphorn.
// Only harmonics that belong to C major are used: no 7, 11, 13 or their multiples.
// One beat is 25600 samples, three beats to the bar, 72 bars.
out vec4 O;
const int L=25600,
 // three phrases of twelve bars: 0 holds the note, 1 is a rest
 M[]=int[](1,0,0,8,0,0,12,0,10,8,0,0,9,0,0,6,0,0,1,0,8,10,0,12,15,0,0,12,0,9,8,0,0,0,0,0,
  8,0,10,12,0,0,12,10,9,8,0,0,10,0,12,15,0,0,12,0,10,12,0,0,16,0,12,12,10,9,8,0,6,8,0,0,
  12,0,0,10,0,12,15,0,0,12,0,0,16,0,0,12,0,9,10,0,0,0,0,1,9,0,10,12,0,15,16,0,0,0,0,1),
 H[]=int[](0,0,0,0,1,1,0,2,1,1,0,0, 0,0,1,0,2,2,3,1,0,1,0,0, 2,2,2,1,3,1,2,2,1,2,0,0),
 K[]=int[](8,10,12,9,12,15,10,12,15,10,12,16),
 Z[]=int[](0,1,2,0,2,1);
float osc(int h,int n){return sin(float(h*(n%1100)%1100)/175.07);}
float hash(int n){uint u=uint(n)*747796405u+2891336453u;u=((u>>((u>>28u)+4u))^u)*277803737u;return float(u>>8)/8388608.-1.;}
int phrase(int b){return Z[b/36]*36+b%36;}
float horn(int n){
 if(n<0)return 0.;
 int b=n/L,j=b,h;
 for(int i=0;i<9&&j>0&&M[phrase(j)]==0;i++)j--;
 h=M[phrase(j)];
 if(h<2)return 0.;
 float a=float(n-j*L)/48e3,e=smoothstep(0.,.09,a)*(.75+.25*smoothstep(.1,.9,a)),y=0.,
  p=float(h*(n%1100)%1100)/175.07-float(h)*.1*exp(-a*25.)+.05*float(h)*smoothstep(.5,1.2,a)*sin(a*30.)*.3;
 if(b<215&&M[phrase(b+1)]!=0)e*=smoothstep(0.,.06,float((b+1)*L-n)/48e3);
 for(int i=1;i<10;i++)y+=sin(p*float(i))*exp(-float(i-1)*(1.15-.6*e))*(i==1?.8:1.);
 return y*e;
}
void main(){
 int n=int(gl_FragCoord.y)*4096+int(gl_FragCoord.x),b=n/L,q=b/3,s=q/12,c=H[phrase(b)/3],j,h;
 float t=float(n)/48e3,a,e,y,x,
  // which players are on, by picture
  full=s==1||s==5?1.:0.,dul=s==1||s==5?.8:s==2||s==4?1.:0.,fogs=s==3?1.:0.;
 vec2 d=vec2(0),w=vec2(0),v;
 // alphorn, and the answer from the rock wall
 y=horn(n)*(s==4?0.:s==2?.12:.2);
 d+=y*vec2(.8,1);w+=y*.6;
 y=(s==4?0.:s==2?.12:.2);
 w+=y*vec2(.55*horn(n-52000),.45*horn(n-83000));
 // hammered dulcimer in quavers
 for(int i=0;i<10;i++){
  j=n/12800-i;if(j<0)break;
  int B=j/2,k=j%6;
  s=B/36;
  e=s==0||s==3?0.:1.;
  h=K[H[phrase(B)/3]*3+int[](0,2,1,2,0,1)[k]]*(k==3||k==4||s==4&&k==1?2:1);
  // at night it carries the tune
  if(s==4&&k%2==0&&M[phrase(B)]>1)h=M[phrase(B)]*2,e*=1.7;
  a=float(n-j*12800)/48e3-.012*(.5+.5*hash(j));
  if(a<0.||B>=210)continue;
  y=0.;
  for(int m=1;m<8;m++)y+=(osc(h*m,n)+.7*sin(float(h*m*(n%1100)%1100)/175.07+a*float(m)*3.))/float(m)*exp(-a*(1.6+float(m)*1.4));
  y+=hash(n)*exp(-a*220.)*.8;
  y*=e*(k==0?.085:.055)*smoothstep(0.,.0015,a)*(j<n/12800-8?1.-fract(float(n)/12800.):1.);
  x=hash(j+99)*.35;
  d+=y*vec2(1.-x,1.+x);w+=y*.45;
 }
 s=q/12;
 // strings: each chord swells and hands over
 a=float(n%(L*3))/float(L*3);
 e=smoothstep(0.,.22,a)*smoothstep(1.,.86,a)*(s==0?.35*smoothstep(12.,17.,t):s==3?1.5:s==4?.7:1.)*smoothstep(112.,107.,t);
 for(int i=0;i<3;i++)for(int m=1;m<6;m++){
  h=K[c*3+i]*m;x=float(h*(n%1100)%1100)/175.07;y=float(m)*(1.+float(i));
  v=sin(x+vec2(1,-1)*(y+t*(.8+.25*y)))+sin(x+vec2(-2,2)*sin(t*.9+y)*.7);
  v*=e*.017*exp(-float(m-1)*.75);d+=v;w+=v*.8;
 }
 // plucked bass on one, a lift on three
 j=b%3;
 if(s>0&&s!=3&&q<70){
  h=c%3==0?2:3;
  a=float(n%(L*3))/48e3;
  if(j==2&&q%2>0)a=float(n%L)/48e3,h=h==2?3:6;
  y=(osc(h,n)+.6*osc(h*2,n)*exp(-a*3.)+.35*osc(h*3,n)*exp(-a*5.)+(h==2?.5*osc(1,n):0.))*exp(-a*1.9)*smoothstep(0.,.006,a)*smoothstep(1.6,1.5,a);
  if(!(j==2&&q%2>0)||a<.52)d+=y*.17*(1.-smoothstep(.5,.533,j==1?0.:j==2&&q%2<1?0.:a*(j==2?1.:0.)));
  // brushes: a circle on the snare for each beat, taps on two and three
  a=float(n%L)/48e3;
  x=hash(n/3)-hash(n/3-1);y=hash(n)-hash(n-1);
  e=sin(3.1416*a/.5333);e*=e*(j==0?.05:.03);
  y=x*e*.55+(j>0?y*.09*exp(-a*32.):0.)+(j==2&&a>.355?y*.05*exp(-(a-.355)*45.):0.);
  y*=full+.45*dul;
  d+=y*vec2(.8,1.1);w+=y*.12;
  // felt drum
  if(j==0)d+=full*.28*sin(65.45*a*6.283-8.*exp(-a*28.))*exp(-a*9.)*smoothstep(0.,.004,a);
 }
 // cowbells far down on the meadow
 if(s==1)for(int i=0;i<4;i++){
  j=n/9600-i;a=float(n%9600+i*9600)/48e3;
  if(hash(j*7)>.1){h=int[](12,16,20)[int(hash(j*3)*1.5+1.5)];y=(osc(h,n)+.6*osc(h*3/2,n)+.4*osc(h*4,n))*exp(-a*9.)*(1.-a/.8)*.012;w+=y*vec2(1.+hash(j),1.-hash(j));}
 }
 // wind over the fog
 O=vec4(d,w)*smoothstep(115.2,113.,t);
}
