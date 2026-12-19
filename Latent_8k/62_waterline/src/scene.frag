#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
int gA;
float gT,gSc,gCu,gWh;
vec2 gD;
vec3 gS,gSC,gTp,gHr,gFg;
float st(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float h3(vec3 p){return fract(sin(dot(p,vec3(127,312,75)))*4e4);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f*=f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+1.),f.x),f.y),f.z);}
float f2(vec2 p){float v=0.,a=.5;for(int i=0;i<3;i++){v+=a*n3(vec3(p,0));p=p*2.1+13.;a*=.5;}return v;}
float bx(vec3 p,vec3 b){vec3 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);}
float cy(vec2 a,float z,float r,float h){vec2 d=abs(vec2(length(a),z))-vec2(r,h);return min(max(d.x,d.y),0.)+length(max(d,0.));}
void U(float x,int m){if(x<gD.x)gD=vec2(x,float(m));}
void B0(vec3 p,vec3 b,int m){U(bx(p,b),m);}
vec3 tk(vec3 p){p.x-=gCu*p.z*p.z*.01;return p;}
float wh(vec3 p,float r,float w){float l=length(p.yz);return min(min(max(abs(l-r*.9)-r*.1,abs(p.x)-w),cy(p.yz,p.x,r*.2,w*1.1)),max(max(abs(sin((atan(p.y,p.z)+gWh)*5.))*l-.04,l-r*.9),abs(p.x)-w*.5));}
float rf(vec3 p,float y,float z){return max(max(abs(length(vec2(p.x*.6,p.y-y))-1.2)-.1,abs(p.z)-z),y+.7-p.y);}
vec2 map(vec3 pw){
vec3 p=tk(pw),ps=vec3(abs(p.x),p.y,p.z);
float s=p.z+gSc,rx=abs(abs(p.x)-.8);
gD=vec2(min(max(rx-.07,abs(p.y+.06)-.1),max(rx-.1,abs(p.y)-.04)),10);
B0(vec3(p.x,p.y+.1,mod(s,.8)-.4),vec3(1.2,.07,.1),9);
if(abs(p.x)<3.&&p.y<5.){
if(p.z>-4.6){
vec3 pb=p-vec3(0,2.4,1.4),ph=p-vec3(0,2.7,4.7),pt=p-vec3(0,3.7,3.6),pp=p-vec3(0,.7,4.9),pc=ps-vec3(1.2,.9,3.8),pw2=ps-vec3(.9,.9,clamp(floor((p.z+1.4)/1.8+.5),0.,2.)*1.8-.4);
vec2 ck=vec2(sin(gWh),cos(gWh))*.3;
U(cy(pb.xy,pb.z,1.,3.),p.z>3.2?2:1);U(length(vec3(p.x,p.y-2.4,(p.z-4.3)*2.))-.9,2);
U(max(abs(length(pb.xy)-1.)-.02,p.z>3.?abs(p.z-3.2)-.06:abs(mod(p.z+.4,1.4)-.7)-.05),3);
U(cy(ph.xy,ph.z,.3,.25),3);U(cy(ph.xy,ph.z-.24,.22,.1),6);B0(p-vec3(0,2,4.7),vec3(.3,.2,.06),1);
U(max(length(pt.xz)-(.3+.2*ss(.1,.6,pt.y)),abs(pt.y)-.6),2);U(max(abs(length(pt.xz)-.4)-.03,abs(pt.y-.6)-.05),3);
U(length(vec3(p.x,p.y-3.4,p.z-1.4))-.4,3);
U(bx(p-vec3(0,2.9,-2.8),vec3(1.3,1.2,1.2))-.06,1);U(rf(p+vec3(0,0,2.8),3.3,1.6),2);
U(max(bx(ps-vec3(1.38,3.1,-2.8),vec3(.06,.4,.8)),.04-abs(p.z+2.8)),5);
B0(ps-vec3(1,3.3,-1.4),vec3(.3,.3,.06),5);B0(ps-vec3(1.38,2.4,-2.8),vec3(.03,.1,1.3),4);
B0(p-vec3(0,1.6,1.3),vec3(1.4,.1,3.2),2);B0(ps-vec3(1.4,1.7,1.3),vec3(.04,.05,3.1),4);B0(p-vec3(0,1,1),vec3(.7,.6,3.5),2);
U(min(max(max(max(pp.z+pp.y*.9+abs(pp.x)*.7-1.,abs(pp.y)-.5),max(-pp.z-.4,-pp.y-.5)),abs(mod(p.x+.08,.15)-.08)-.03),bx(p-vec3(0,1.3,4.6),vec3(1.3,.1,.3))),2);
B0(p-vec3(0,1.5,4.8),vec3(1.3,.04,.1),3);U(cy(pc.xy,pc.z,.4,.7),2);
U(wh(pw2,.9,.1),2);U(cy(pw2.yz,pw2.x-.1,.2,.04),3);U(wh(ps-vec3(.9,.5,4.2),.5,.1),2);
vec3 rA=vec3(1.1,.9+ck.x,-.4+ck.y),rB=vec3(0,0,3.6);U(length(ps-rA-rB*st(dot(ps-rA,rB)/13.))-.06,3);
B0(p-vec3(0,1.2,-2.6),vec3(.6,.2,.5),5);}
else if(p.z>-10.){
U(bx(p-vec3(0,2.3,-7),vec3(1.3,1.1,2.3))-.06,1);
B0(ps-vec3(1.4,2.2,-7),vec3(.03,.1,2.4),4);B0(p-vec3(0,1.1,-7),vec3(1,.4,2.2),2);
U(max(length((p-vec3(0,3.3,-6.7))*vec3(.8,1.5,.5))-1.,3.3-p.y),13);
U(wh(ps-vec3(.9,.5,p.z<-7.?-8.2:-5.6),.5,.1),2);B0(p-vec3(0,1.6,-4.3),vec3(.5,.4,.5),2);}
else if(p.z>-64.){
float lz=mod(-p.z-10.,10.8)-5.4;vec3 q=vec3(p.x,p.y,lz);
U(bx(q-vec3(0,2.5,0),vec3(1.3,1.2,5))-.06,1);U(rf(q,3.,5.1),4);
B0(vec3(ps.x-1.38,p.y-2.2,lz),vec3(.03,.1,5),4);
if(abs(lz)<4.4)B0(vec3(ps.x-1.38,p.y-2.9,mod(lz+4.4,1.1)-.5),vec3(.05,.4,.4),5);
B0(q-vec3(0,1,0),vec3(1.1,.3,4.8),2);B0(vec3(p.x,p.y-2.4,abs(lz)-5.4),vec3(.9,1,.4),2);
U(wh(vec3(ps.x-.9,p.y-.5,abs(abs(lz)-3.4)-.9),.5,.1),2);}}
if(gA<2){
float az=mod(s,13.5)-6.8,wl=max(bx(vec3(p.x,p.y+14.5,0),vec3(2.2,13.5,1e3)),-min(length(vec2(az,p.y+7.2))-4.9,max(abs(az)-4.9,p.y+7.2)));
U(min(min(bx(vec3(p.x,p.y+1.,0),vec3(2.4,.9,1e3)),bx(vec3(abs(p.x)-2.3,p.y-.2,0),vec3(.2,.5,1e3))),min(wl,bx(vec3(p.x,p.y+2.,0),vec3(2.7,.3,1e3)))),7);
vec2 xz=vec2(p.x,p.z+gSc*.4);float dG=abs(xz.x-sin(xz.y*.02)*16.),h=-26.+(ss(18.,50.,dG)*34.+ss(46.,82.,dG)*36.)*(.7+.5*f2(xz*.02+3.));
U((p.y-h-sin(h*.7)*ss(16.,45.,dG))*.6,8);
if(gA==1&&gT>32.)U(max(70.-(gT-32.)*10.-p.z,4.3-length(vec2(p.x,p.y-2.))),8);}
else if(gA==2){
float cv=p.y>2.?length(vec2(p.x,p.y-2.))-4.2:max(abs(p.x)-4.,p.y-5.);
U(min(min(-cv,max(-cv-.3,abs(mod(s,5.2)-2.6)-.3)),p.y+.2),11);
B0(vec3(p.x,p.y-5.9,mod(s+2.6,10.4)-5.2),vec3(.5,.1,1),12);}
return gD;}
vec3 nrm(vec3 p){vec2 e=vec2(.01,0);float d=map(p).x;return normalize(vec3(map(p+e.xyy).x-d,map(p+e.yxy).x-d,map(p+e.yyx).x-d));}
float mrc(vec3 ro,vec3 rd,float mx,int s,out float m){float t=.05;m=0.;int l=s+min(int(R.w),0);for(int i=0;i<100;i++){if(i>=l||t>mx)break;vec2 h=map(ro+rd*t);if(h.x<.003*(1.+t*.08)){m=h.y;return t;}t+=h.x*.85;}return mx;}
vec3 sky(vec3 rd){
vec3 c=mix(gHr,gTp,pow(st(rd.y),.6));float mu=max(dot(rd,gS),0.);c+=gSC*(pow(mu,10.)*.35+pow(mu,70.)*.7);
if(gA<2&&rd.y>.02)c=mix(c,mix(vec3(.2,.2,.4),gSC+vec3(.3,.2,.1),.4+.6*mu*mu),ss(.5,.8,f2(rd.xz/(rd.y+.2)+vec2(0,gT*.02)))*ss(.02,.2,rd.y)*.7);
if(gA>2){float md=acos(st(mu));c=mix(c,mix(vec3(1.5,.5,.1),vec3(3,1.6,.6),.3+.7*n3(vec3(rd.xy*24.,0))),ss(.1,.09,md))+vec3(1,.4,.1)*exp(-md*9.)*.5+vec3(.6,.2,.3)*exp(-abs(rd.y)*11.)*.3;
if(rd.y>.04){vec3 sp=rd*130.,sf=fract(sp)-.5;if(h3(floor(sp))>.98)c+=exp(-dot(sf,sf)*44.)*ss(.04,.3,rd.y)*2.;}}
else c+=gSC*ss(.997,.999,mu)*4.;
return c;}
vec3 shd(vec3 p,vec3 n,vec3 rd,float m){
int mi=int(m);vec3 pt=tk(p);float sz=pt.z+gSc;
if(mi==5)return mix(vec3(2.8,1.5,.5),vec3(1.2,.6,.2),fract(floor(pt.z*.9)*1.3)*.5);
if(mi==6)return vec3(9,8,5);if(mi==12)return vec3(6,3,1);
vec3 al=mi==1?vec3(.5,.04,.03):mi==2?vec3(.05):mi==3?vec3(1,.7,.3):mi==4?vec3(.9,.8,.6):mi==7?vec3(.7,.4,.2):mi==9?vec3(.2,.1,0):mi==10?vec3(.7):vec3(.1);
float rg=mi<3?.3:mi==3||mi==10?.2:mi==4?.3:.9,mt=mi==1?.2:mi==2?.7:mi==3||mi==10?1.:0.;
if(mi==7)al*=(.8+.2*n3(vec3(sz*.3,p.y,0)))*(.7+.3*step(.1,abs(fract(p.y)-.5))*step(.1,abs(fract(sz*.5+.5*floor(p.y))-.5)));
if(mi==8)al=mix(vec3(.4,.1,.07),vec3(.7,.3,.1),sin(p.y+f2(p.xz*.06)*4.)*.5+.5);
if(mi==9||mi==11)al*=.8+.4*n3(p);
if(mi==1&&pt.z>4.6&&abs(pt.x)<.3&&abs(pt.y-2.)<.15)al=mix(al,vec3(1,.9,.3),texture(B,vec2(.5+pt.x*.5,(2.5-(pt.y-2.)/.3)/4.)).a);
vec3 v=-rd;float nl=max(dot(n,gS),0.),sh=gA==2?.15:nl>0.?1.:0.;
if(gA!=2&&nl>0.){float s=.1;int l=8+min(int(R.w),0);for(int i=0;i<8;i++){if(i>=l)break;float hd=map(p+n*.04+gS*s).x;if(hd<.01){sh=.16;break;}sh=min(sh,7.*hd/s);s+=clamp(hd,.3,3.);}sh=st(sh);}
float ao=st(.6+map(p+n*.2).x*2.),sp=mix(96.,10.,rg*rg);
vec3 f0=mix(vec3(.04),al,mt),fr=f0+(1.-f0)*pow(1.-max(dot(n,v),0.),5.),
c=al*(1.-mt)*(gSC*nl*sh+mix(gFg*.2,gTp*.6+gHr*.2,n.y*.5+.5)*ao*(gA==2?.2:.7))+fr*(gSC*pow(max(dot(n,normalize(gS+v)),0.),sp)*sp*.04*sh*(1.-rg*.6)+sky(reflect(rd,n))*(1.-rg)*ao*(gA==2?.2:.9));
vec3 hd=p-vec3(0,2.7,5);float hl=length(hd);
if(hl<46.&&hd.z>0.)c+=al*vec3(2.8,2,1.3)*pow(st(dot(hd/hl,vec3(0,-.1,1))),9.)/(1.+hl*hl*.02);
if(gA==2){vec3 ld=vec3(0,5.6,pt.z-(mod(sz+2.6,10.4)-5.2))-p;c+=al*vec3(2.4,1.2,.4)*(20./(2.5+dot(ld,ld)))*max(dot(n,normalize(ld)),.2);}
return c;}
vec3 vol(vec3 ro,vec3 rd,float mx){
vec3 ac=vec3(0);float tr=1.;int sn=(gA==2?20:36)+min(int(R.w),0);
float dt=min(mx,gA==2?44.:72.)/float(sn),t=(.3+.3*h3(vec3(gl_FragCoord.xy,gT)))*dt;
for(int i=0;i<36;i++){if(i>=sn||tr<.06)break;vec3 p=ro+rd*t,pt=tk(p);
if(pt.z>4.6&&pt.z<50.){float z=pt.z-4.7,r=.3+z*.2,d=length(pt.xy-vec2(0,2.7-z*.04));if(d<r)ac+=vec3(3,2.4,1.3)*exp(-d*d/(r*r*.4))/(1.+z*.1)*(gA==2?.05:.02)*dt*tr;}
if(gA!=2&&pt.z<4.5&&pt.z>-48.&&pt.y>3.6&&pt.y<19.&&abs(pt.x)<11.){
float ag=max(0.,(3.6-pt.z)/18.),ri=4.4+ag*4.-ag*ag*.3,ra=.4+ag*2.1,di=length(vec2(pt.x-sin(ag*2.+gT)*.4*ag,pt.y-ri));
if(di<ra*1.3){vec3 q=vec3(pt.x*.8,pt.y*.7-gT*.8,(pt.z+gSc*.8)*.5);float ds=st((1.2-di/ra)*((.6*n3(q)+.4*n3(q*2.+7.))*1.6-.2));
if(ds>.01){float tl=st((pt.y-ri)/ra*.6+.5),a=ds*.3*dt;
ac+=(mix(gTp*.5+.1,gSC*1.3*(.6+.7*st(dot(rd,gS)*.5+.5))+.3,tl)+vec3(2,.7,.2)*exp(-ag*3.)*(1.-tl))*a*tr;tr*=exp(-a*1.4);}}}
t+=dt;}return ac;}
float whv(vec2 x){float b=max(0.,4.6-x.y),w=abs(abs(x.x)-.9-b*.3);return sin(w*9.-gT*8.)*exp(-w)*st(b*.2)*.04+(n3(vec3(x.x*2.,x.y+gSc*.6,0))-.5)*.01;}
void main(){
gT=R.z;gSc=gT*18.;gWh=-gSc/.86;vec2 uv=(gl_FragCoord.xy-.5*R.xy)/R.y;
int si=min(int(gT/7.5),10);float k=st((gT-float(si)*7.5)/(si==10?17.:7.5)),fv=46.,a;
vec3 ro,ta;gCu=0.;gA=si<2?0:si<5?1:si<7?2:si<10?3:4;
if(si<2){ro=si<1?mix(vec3(6,2,4),vec3(8,2,9),k):mix(vec3(5,2,10),vec3(8,4,13),k);ta=vec3(0,2,1);}
else if(si==2){a=mix(.56,1.15,k);ro=vec3(sin(a)*29.,mix(9.,13.,k),cos(a)*16.-6.);ta=vec3(-2,-2,-12);fv=48.;}
else if(si==3){ro=mix(vec3(16,-2,-22),vec3(12,3,6),k);ta=vec3(0,1,mix(-8.,-4.,k));}
else if(si==4){ro=mix(vec3(9,7,14),vec3(3,4,11),k);ta=vec3(0,2,22.*k*k);fv=mix(46.,52.,k);}
else if(si==5){ro=mix(vec3(3,2,11),vec3(2,2,8),k);ta=vec3(0,2,0);fv=50.;}
else if(si==6){ro=mix(vec3(2,1,-4),vec3(2,1,1),k);ro.y+=sin(gT*55.)*.02;ta=mix(vec3(0,2,14),vec3(0,2,28),k);fv=52.;}
else if(si==7){ro=mix(vec3(7,2,-15),vec3(10,3,-19),k);ta=vec3(0,2,24);fv=48.;}
else if(si==8){ro=mix(vec3(23,2,-24),vec3(19,3,-6),k);ta=vec3(0,2,mix(-12.,-4.,k));fv=44.;}
else if(si==9){ro=mix(vec3(9,5,-26),vec3(3,9,-36),k);ta=vec3(0,2,18);}
else{ro=mix(vec3(6,8,-38),vec3(16,18,-84),k);ta=vec3(0,2,32);}
if(gA==0){float u=ss(2.,14.,gT);gTp=mix(vec3(.02,.05,.2),vec3(.1,.2,.5),u);gHr=mix(vec3(.3,.2,.2),vec3(1,.5,.3),u);gSC=mix(vec3(1,.5,.3),vec3(2.4,1.4,.7),u);gFg=mix(vec3(.1),vec3(.6,.4,.2),u);gS=normalize(vec3(-.7,.2,-.4));}
else if(gA==1){gCu=.8*sin((gT-15.)*.16+.4);gTp=vec3(.04,.2,.6);gHr=vec3(1,.6,.3);gSC=vec3(2.7,1.7,.9);gFg=vec3(.6,.4,.3);gS=normalize(vec3(-.7,.3,-.3));}
else if(gA==2){gTp=vec3(.01);gHr=vec3(.04);gSC=vec3(.3,.2,.2);gFg=vec3(.02);gS=vec3(0,.2,1);}
else{gTp=vec3(.01,.02,.1);gHr=vec3(.3,.1,.2);gSC=vec3(2,.9,.3);gFg=vec3(.1,.06,.1);gS=normalize(vec3(0,.15,1));}
vec3 fw=normalize(ta-ro),ri=normalize(cross(fw,vec3(0,1,0))),rd=normalize(uv.x*ri+uv.y*cross(ri,fw)+.5/tan(radians(fv*.5))*fw);
float m=0.,mx=gA==2?90.:175.,t=mrc(ro,rd,mx,92,m),wY=gA>2?-.1:gA==1?-24.:-999.,tW=rd.y<-.001?(wY-ro.y)/rd.y:1e5;
vec3 c=sky(rd);
if(tW>.05&&tW<t&&tW<mx){
vec3 wp=ro+rd*tW,n=gA>2?normalize(vec3(whv(wp.xz)-whv(wp.xz+vec2(.05,0)),.08,whv(wp.xz)-whv(wp.xz+vec2(0,.05)))):vec3(0,1,0),rr=reflect(rd,n),rc=sky(rr);
if(gA>2){float rm=0.,rt=mrc(wp+vec3(0,.02,0),rr,90.,46,rm);if(rm>0.){vec3 rp=wp+rr*rt;rc=shd(rp,nrm(rp),rr,rm);}
float bz=max(0.,4.6-wp.z),wd=abs(abs(wp.x)-.9-bz*.3),fr=.2+pow(1.-max(dot(n,-rd),0.),4.)*.8;
c=mix(vec3(.01,.02,.05),rc,fr)+vec3(1,.6,.3)*exp(-wd*5.)*st(bz*.2)*exp(-bz*.02)*(.5+.5*sin(wd*14.-gT*8.))*.5+vol(wp,rr,rt)*fr*.5;}
else c=mix(vec3(.02,.2,.3),rc,.2+.7*pow(1.-max(dot(n,-rd),0.),4.));
t=tW;}else if(m>0.){vec3 p=ro+rd*t;c=shd(p,nrm(p),rd,m);}
if(gA==2)c+=mix(vec3(.4,.3,.7),vec3(2,1.3,.7),ss(44.,52.,gT))*exp(-dot(rd.xy,rd.xy)*24.)*ss(44.,52.,gT)*step(.2,rd.z)*1.6;
c=mix(c,gFg,(1.-exp(-t*(gA==2?.02:gA>2?.004:.006)))*.6)+vol(ro,rd,t);
if(gA==0||gA==2)for(int i=0;i<14;i++){float f=float(i),lf=fract(gT*1.6+fract(f*.7)),sd=mod(f,2.)<1.?1.:-1.;
vec3 sp=vec3(sd*.9,.2,3.-mod(f,3.)*2.)+vec3(sd*(.5+fract(f*.9)),1.5,-14.)*lf-vec3(0,4.*lf*lf,0);
float th=dot(sp-ro,rd);if(sp.y>0.&&th>0.&&th<t)c+=mix(vec3(4,1,.2),vec3(7,5,2),1.-lf)*exp(-dot(ro+rd*th-sp,ro+rd*th-sp)*500.)*(1.-lf);}
float lm=dot(c,vec3(.2,.7,.1));O=vec4(max(c,0.),ss(.9,3.,lm)*min(lm,10.));
}
