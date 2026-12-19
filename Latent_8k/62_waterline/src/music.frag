#version 300 es
precision highp float;
out vec4 O;
const float T=6.2832,B=.46875,BR=1.875;
vec4 o;
float hz(float m){return 440.*exp2((m-69.)/12.);}
float hs(float p){p=fract(p*.103);p*=p+33.;return fract(p*(p+p))*2.-1.;}
float n1(float x){float i=floor(x),f=fract(x);return mix(hs(i),hs(i+1.),f*f*(3.-2.*f));}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
void X(float v,float p,float w){o+=vec4(v*(1.-p),v*p,v*w,v*w);}
float brW(float p,float b){float s=0.,h=1.;for(;h<7.;h++)s+=sin(p*h)/sqrt(h)*exp(-h*(.6-b*.4));return s;}
vec2 wh(float t,float t0,float d,vec3 n){
float u=t-t0;if(u<0.||u>d+1.3)return vec2(0);
float pd=1.-.01*ss(0.,.16,.16-u)-.02*ss(d-.1,d+.5,u),s=0.;
for(int i=0;i<3;i++){float p=T*hz(n[i])*pd*u;s+=sin(p)*.5+sin(p*2.)*.3+sin(p*3.)*.2;}
return vec2(.9,1)*(s*.35+(hs(floor(t*1e4))+n1(t*2800.))*.11)*ss(0.,.14,u)*exp(-max(0.,u-d)*2.2);}
void main(){
const int SC[11]=int[11](0,64,66,68,69,71,73,75,76,78,80);
const int MP[8]=int[8](805666933,1879384117,1610952773,1073754144,805666970,-1878499242,1887473744,1342177280);
const ivec4 C[10]=ivec4[10](ivec4(9,12,16,19),ivec4(7,11,14,16),ivec4(5,9,12,16),ivec4(4,8,11,14),ivec4(0,4,7,14),ivec4(-1,2,7,11),ivec4(2,5,9,12),ivec4(7,11,14,19),ivec4(7,11,14,17),ivec4(0,4,7,11));
int ix=int(gl_FragCoord.x)+int(gl_FragCoord.y)*4096;if(ix>=4416000){O=vec4(0);return;}
o=vec4(0);
float t=float(ix)/48e3,bF=t/B,br=t/BR,iB=fract(br),a16=fract(bF*4.)*.12,a8=fract(bF*2.)*.23,aB=fract(bF)*B;
int b=int(br),s16=int(bF*4.),s8=int(bF*2.),b16=s16&15,b8=s8&7;
int ci=b<8?(b==7?7:b&3):b<16?int[8](4,5,0,2,9,6,7,8)[b-8]:b<28?(b==25?7:int[4](0,2,6,3)[b&3]):b<36?int[8](4,5,0,2,6,9,2,7)[b-28]:b==44||b>45?9:int[4](2,9,6,8)[b&3];
vec4 ch=vec4(C[ci]+40);
float c1=step(br,8.)*ss(0.,1.5,t),c2=step(8.,br)*step(br,20.),c3=step(20.,br)*step(br,28.),c4=step(28.,br)*step(br,40.),c5=step(40.,br),dr=c2+c3+c4,ef=1.-ss(84.,91.,t),hn=hs(float(ix)*.7)-hs(float(ix-1)*.7);
X((hn+n1(t*3e3))*.5*exp(-a8*14.)*((b8&1)==0?1.:.6)*(.14*c1+.08*c2+.15*c3+.07*c4+.05*c5*ef),.5+.25*sin(bF*3.),0.);
float rP=fract(bF*.5)*.94,r2=rP-.12,r3=rP-B;
X(((exp(-rP*115.)*sin(T*1280.*rP)+exp(-rP*85.)*hn*.3)*.8+step(0.,r2)*(exp(-r2*130.)*sin(T*960.*r2)+exp(-r2*90.)*hn*.4)+step(0.,r3)*exp(-r3*150.)*sin(T*1680.*r3)*.6)*(.18*c1+.13*c2+.2*c3+.1*c4+.14*c5)*ef,.5,.25);
float dM=(ss(2.,6.,br)*.5+.5*dr)*(1.-c5);
if(b>1&&(c3+c4>.5?b16%4==0:b16==0||b16==8))X(sin(T*(50.+140.*exp(-aB*40.))*aB)*exp(-aB*13.)*(.6*dM+.14*c4),.5,0.);
if(dM>.01&&(b>3||b16==4||b16==12)){bool bk=b16==4||b16==12,fl=(b==7||b==19||b==27)&&b16>7;
if(bk||fl)X((hn*.5+hs(float(ix)*.9)*.4+sin(T*220.*a16)*.4*exp(-a16*38.))*exp(-a16*22.)*(bk?.6:.3+.07*float(b16-8))*dM,.5,.35);}
if(b>3&&b<40)X(hn*exp(-a16*40.)*.16*(c4>.5?1.2:.9),.6,0.);
float crA=b>7&&b<12?t-15.:b>19&&b<23?t-37.5:b>27&&b<32?t-52.5:b>35&&b<44?t-67.5:99.;
if(crA>=0.&&crA<4.)X((hn*.6+hs(float(ix)*.3)*.4)*exp(-crA*1.6)*.36,.5,.5);
float bN=ch.x-12.+(c2+c4>.5&&(b8==3||b8==7)?7.:c2+c4>.5&&(b8==2||b8==6)||c3>.5&&(b8&1)==1?12.:0.);
float bp=T*hz(bN)*t,bs=(sin(bp)*.5+sin(bp*2.)*.35+sin(bp*3.)*.2)*(c5>.5?exp(-iB*1.2):exp(-a8*5.))*(.16*c1+.26*dr+.14*c5)*ef*2.;
X(c3>.5?tanh(bs*.7)*1.7:bs,.5,0.);
float pG=(.14*c1+.2*c2+.13*c3+.22*c4+.22*c5)*ef*.36;
for(int i=0;i<4;i++){float e=c5>.5?.65+.35*exp(-iB*1.4):c2+c4>.5?.5+.5*exp(-aB*3.):.8,vp=T*hz(ch[i]+12.+(c4>.5&&i==3?12.:0.))*(1.+float(i-1)*.003)*t;X((sin(vp)*.5+sin(vp*2.)*.3*e+sin(vp*3.)*.15*e)*e*pG,float(i&1),1.4);}
if(c3>.5){float af=hz(ch[b16&3]+12.);X((sin(T*af*t)*.5+sin(T*af*2.*t)*.3)*exp(-a16*13.)*.2,.5+.4*sin(float(s16)),.65);}
if(c4+c5>.5&&b<46){float cf=hz(ch[(b8*3)&3]+24.);X((sin(T*cf*a8+sin(T*cf*2.8*a8)*exp(-a8*4.)*.6)*.7+sin(T*cf*2.*a8)*.3)*exp(-a8*2.6)*(c4>.5?.16:.12*ef),.5+.4*sin(float(s8)),.9);}
if(b>7&&b<16||b>27&&b<40){int sl=(b>35?b-36:b>27?b-28:b-8)*8+b8,nt=0;float nA=0.;
for(int k=0;k<8;k++)if(sl>=k){int q=(sl-k)&63,d=(MP[q>>3]>>((7-(q&7))*4))&15;if(d>0){nt=SC[d];nA=a8+float(k)*.234;break;}}
if(nt>0&&nA<2.2){float mf=hz(float(nt)+(b>27?12.:0.))*(1.-.01*exp(-nA*28.)),bt=(.55+.4*exp(-nA*2.))*(b>27?1.2:1.);
X((brW(T*mf*nA,bt)*.75+brW(T*mf*1.003*nA,bt*.85)*.5+(b>27?brW(T*mf*.5*nA,bt*.7)*.35:0.))*ss(0.,.02,nA)*exp(-nA*.7)*(b>27?.44:.4),.5,.56);}}
if(b==18||b==19||b==26||b==27){float b0=b<20?33.75:48.75,u=clamp((t-b0)/3.75,0.,1.);X(((n1(t*(800.+u*3400.))+hn)*.33+sin(T*hz(52.+u*19.)*(t-b0))*.2)*u*u*.5,.5,.6);}
vec2 w=vec2(0);for(int i=0;i<4;i++)w+=wh(t,float[4](11.2,34.1,52.5,82.9)[i],float[4](2.4,1.4,2.8,3.6)[i],i==1?vec3(61,64,68):vec3(64,68,71))*.28;
O=clamp(o+vec4(w*.55,w),-2.,2.);
}
