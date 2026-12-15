#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;
const float BT=1.875;
float t;
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f*=f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return .53*vn(p)+.27*vn(p*2.1+3.1)+.14*vn(p*4.3+7.)+.06*vn(p*8.7+1.);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float sdBox(vec2 p,vec2 b){vec2 d=abs(p)-b;return length(max(d,0.))+min(max(d.x,d.y),0.);}
float seg(vec2 p,vec2 a,vec2 b){vec2 pa=p-a,ba=b-a;float h=sat(dot(pa,ba)/dot(ba,ba));return length(pa-ba*h);}
float ln(float v){return abs(v)/max(fwidth(v),1e-6);}
float ink(float v,float w){return 1.-ss(w,w+1.3,ln(v));}
float wl(float v,float w){float s=sin(v);return 1.-ss(w,w+1.3,abs(s)/max(fwidth(s),1e-6));}
float pen(float d,float w){return 1.-ss(w,w+1.3,abs(d)*R.y);}
void main(){
 vec2 p=(gl_FragCoord.xy-.5*R.xy)/R.y;
 t=abs(R.z);
 float b=t/BT;
 float sur=ss(40.4,45.5,b);
 float rollX=mix(-.82,.82,ss(32.7,35.9,b));
 float press=ss(rollX+.02,rollX-.02,p.x);
 float rv=ss(32.3,32.8,b)*(1.-ss(35.95,36.4,b));
 // ---- paper on baize ----
 float sb=sdBox(p,vec2(.655,.375));
 float paper=ss(.0012,-.0012,sb);
 vec3 bg=vec3(.028,.064,.052);
 bg*=.5+.85*fbm(p*vec2(34.,22.))+.22*vn(p*vec2(420.,46.));
 bg*=1.-.95*dot(p*vec2(.75,.9),p*vec2(.75,.9));
 bg*=1.-.6*exp(-max(sb,0.)*30.);
 float fb=fbm(p*vec2(30.,120.))*.55+fbm(p*vec2(130.,26.))*.45;
 vec3 pc=vec3(.925,.878,.775)*(.95+.09*fb);
 pc*=1.-.12*sat(length(p*vec2(.8,1.)))-.02;
 pc*=1.+.03*(vn(p*vec2(520.,520.))-.5);
 pc*=1.+.07*pen(sdBox(p+vec2(.0016,.0016),vec2(.637,.357)),1.6)-.06*pen(sdBox(p-vec2(.0016,.0016),vec2(.637,.357)),1.6);
 float K=0.,L=0.,Rd=0.,G=0.,thM2=0.,plq=0.;
 // ---- act 0: construction guides ----
 float ga=ss(.2,1.2,b)*(1.-ss(9.0,11.,b));
 float g=0.;
 g+=pen(p.x,1.0)*ss(.34,.46,abs(fract(p.y*11.)-.5))*ss(.47,.44,abs(p.y));
 g+=pen(p.y,1.0)*ss(.34,.46,abs(fract(p.x*14.)-.5))*ss(.68,.64,abs(p.x));
 float wg1=mix(-.68,.68,ss(.9,2.9,b));
 g+=pen(sdBox(p,vec2(.552,.272)),1.1)*ss(wg1+.03,wg1-.03,p.x);
 vec2 OC=vec2(0.,.015),OV=vec2(.200,.165);
 vec2 v=p-OC;
 float ed=(length(v/OV)-1.)*min(OV.x,OV.y);
 float wg2=mix(-.22,.22,ss(1.5,3.0,b));
 g+=pen(ed,1.1)*ss(wg2+.02,wg2-.02,p.x);
 float ax=abs(p.x)-.637, ay=abs(p.y)-.357;
 g+=pen(ax,1.1)*ss(.012,.009,abs(ay))+pen(ay,1.1)*ss(.012,.009,abs(ax));
 G=clamp(g,0.,1.)*ga;
 // ---- plaques (clear lathe areas) ----
 plq=max(plq,ss(.004,-.004,sdBox(p-vec2(0.,.246),vec2(.150,.020))));
 plq=max(plq,ss(.004,-.004,sdBox(p-vec2(0.,-.220),vec2(.205,.037))));
 plq=max(plq,ss(.004,-.004,sdBox(p-vec2(.375,-.188),vec2(.095,.022))));
 plq=max(plq,ss(.004,-.004,sdBox(p-vec2(.375,.250),vec2(.086,.016))));
 plq=max(plq,ss(.004,-.004,sdBox(vec2(abs(p.x)-.375,p.y-.185),vec2(.078,.042))));
 // ---- act 1: frames, border, lathe-work ----
 float w1=mix(-.72,.74,ss(8.0,11.2,b));
 float mw1=ss(w1+.03,w1-.03,p.x);
 K+=(pen(sdBox(p,vec2(.606,.326)),1.7)+pen(sdBox(p,vec2(.596,.316)),.9)+pen(sdBox(p,vec2(.552,.272)),1.5)+pen(sdBox(p,vec2(.543,.263)),.8))*mw1;
 K+=mw1*(pen(sdBox(p-vec2(0.,.246),vec2(.150,.020)),1.2)+pen(sdBox(p-vec2(0.,-.220),vec2(.205,.037)),1.2)
   +pen(sdBox(p-vec2(.375,-.188),vec2(.095,.022)),1.2)+pen(sdBox(p-vec2(.375,.250),vec2(.086,.016)),1.1)
   +pen(sdBox(vec2(abs(p.x)-.375,p.y-.185),vec2(.078,.042)),1.3));
 float bd=sdBox(p,vec2(.574,.294));
 float hor=step(abs(abs(p.y)-.294),abs(abs(p.x)-.574));
 float sp=hor*p.x+(1.-hor)*p.y;
 float band=ss(.0218,.0205,abs(bd));
 L+=band*mw1*wl(bd*1450.+sin(sp*118.+t*.25)*1.5+sin(sp*54.-t*.2)*.9,.78);
 K+=band*mw1*(pen(bd-.0196,1.0)+pen(bd+.0196,1.0))*.9;
 vec2 cc=vec2(.574*sign(p.x),.294*sign(p.y));
 vec2 dc=p-cc;
 float rc=length(dc), tc=atan(dc.y,dc.x);
 float corn=ss(.0295,.0275,rc)*mw1;
 L+=corn*(wl(tc*10.+rc*380.+t*.35,.8)+.8*wl(rc*760.-t*.15,.75));
 K+=corn*(pen(rc-.029,1.4)+pen(rc-.008,1.0));
 float inner=sdBox(p,vec2(.552,.272));
 float inN=ss(0.,-.004,inner);
 float rev1=ss(10.2,14.2,b);
 float w3=mix(-.72,.74,ss(24.2,26.6,b));
 float mw3=ss(w3+.03,w3-.03,p.x);
 float rg=length((p-vec2(0.,.014))/vec2(.56,.28));
 float wash=ss(rev1*1.25+.02,rev1*1.25-.06,rg)*inN;
 float panMask=ss(.205,.215,abs(p.x))*ss(.540,.530,abs(p.x))*ss(.266,.258,abs(p.y));
 vec2 pc0=vec2(.375*sign(p.x),-.03);
 vec2 dp=p-pc0;
 float rp=length(dp), tp=atan(dp.y,dp.x);
 float medAll=ss(.086,.084,rp);
 float panRev=ss(.70,.45,rp+(1.-ss(8.8,13.0,b))*.65);
 L+=panMask*wash*panRev*(1.-medAll*mw3)*(wl(rp*820.+sin(tp*7.+t*.18)*3.4,.72)+.55*wl(tp*22.+rp*240.+t*.1,.7))*.85;
 float tbMask=ss(.202,.192,abs(p.x))*ss(.168,.178,abs(p.y))*ss(.266,.258,abs(p.y))*inN;
 float tbRev=ss(.26,.02,abs(p.x)+(1.-ss(9.2,12.6,b))*.3);
 L+=tbMask*wash*tbRev*(1.-plq)*wl(p.y*1050.+sin(p.x*42.+t*.3)*2.6+sin(p.x*96.-t*.2)*1.1,.75)*.9;
 L*=1.-plq;
 // ---- act 2: oval vignette ----
 float inO=ss(.001,-.001,ed);
 float ovT=ss(16.1,17.2,b);
 K+=(pen(ed,1.6)+pen((length(v/OV)-.945)*.165,.85))*ovT;
 float hy=-.045, xx=v.x, yy=v.y;
 float xb=-.052, yb=-.050, yt=.040;
 float sky=inO*ss(hy+.002,hy-.002,yy);
 float rtx=-.040-xx;
 float rhyp=hy-.016+max(0.,rtx)*.82+.008*sin(xx*230.+1.)+.004*sin(xx*480.);
 float rockM=inO*ss(-.034,-.040,xx)*ss(rhyp+.0008,rhyp-.0008,yy);
 float tw=abs(xx-xb)-mix(.022,.011,sat((yy-yb)/(yt-yb)));
 float tb=max(tw,max(yb-yy,yy-yt));
 float towM=inO*ss(.0008,-.0008,tb);
 float balM=ss(.0008,-.0008,sdBox(vec2(xx-xb,yy-.043),vec2(.017,.003)));
 float lanM=ss(.0008,-.0008,sdBox(vec2(xx-xb,yy-.052),vec2(.009,.009)));
 float y0=.062, y1=.083;
 float rr=(yy-y0)/.021;
 float rwm=inO*ss(y0-.0008,y0+.0008,yy)*ss(y1+.0008,y1-.0008,yy)*ss(.0125*(1.-rr)+.0006,.0125*(1.-rr)-.0006,abs(xx-xb));
 float occ=clamp(towM+balM+lanM+rwm+rockM,0.,1.);
 // sky
 float pgs=mix(.161,hy,ss(16.5,18.6,b));
 float skyW=ss(pgs-.012,pgs+.012,yy);
 float skyv=yy*1150.+2.2*sin(xx*48.+yy*26.+t*.15)+.8*sin(xx*120.-yy*60.-t*.2);
 vec2 cq=(v-vec2(-.085,.085))/vec2(.055,.016);
 skyv+=2.8*exp(-dot(cq,cq))*sin(xx*30.+yy*70.);
 L+=sky*skyW*(1.-occ)*wl(skyv,.8)*.9;
 // sun + rays
 float sT=ss(18.0,19.0,b);
 vec2 ds=v-vec2(.070,.080);
 float rs=length(ds), ts=atan(ds.y,ds.x);
 float sunM=ss(.0215,.0205,rs)*sT*(1.-occ);
 L+=inO*sunM*(wl(rs*900.,.7)*.85+pen(rs-.021,1.4));
 float rayL=wl(ts*14.+t*.25,.95)*ss(.023,.026,rs)*ss(.056,.050,rs);
 float rayS=wl(ts*14.+1.5708,.9)*ss(.023,.026,rs)*ss(.040,.036,rs);
 L+=inO*sT*(rayL+rayS)*.85*(1.-occ);
 // sea
 float sea=inO*ss(hy+.001,hy-.001,yy);
 float wvx=mix(-.21,.21,ss(18.4,20.4,b));
 float seaW=ss(wvx+.02,wvx-.02,xx);
 float amp=1.+sur*.9;
 float seav=yy*1250.+amp*(3.2*sin(xx*52.+yy*62.+t*(.5+.55*sur))+1.6*sin(xx*128.-yy*95.-t*(.8+.5*sur)));
 L+=sea*seaW*(1.-occ)*wl(seav,.85)*(.6+.4*ss(hy,hy-.08,yy));
 K+=inO*(1.-occ)*pen(yy-hy,1.3)*ss(16.9,17.5,b);
 // rocks
 K+=rockM*ss(20.2,21.4,b)*(wl((yy*1.6+xx*.9)*760.,.8)*.95+wl((yy*1.6-xx*1.3)*900.,.75)*ss(rhyp-.03,rhyp-.075,yy)*.85);
 K+=pen(yy-rhyp,1.3)*inO*ss(-.034,-.040,xx)*ss(20.2,21.4,b);
 // boat
 float bt=ss(19.4,20.2,b);
 K+=inO*bt*(pen(seg(v,vec2(.050,hy+.001),vec2(.074,hy+.001)),1.5)+pen(seg(v,vec2(.060,hy+.001),vec2(.060,hy+.025)),1.2)
   +pen(seg(v,vec2(.061,hy+.025),vec2(.073,hy+.003)),1.1));
 K+=inO*ss(18.6,19.2,b)*.9*(pen(seg(v,vec2(-.108,.083),vec2(-.101,.090)),1.1)+pen(seg(v,vec2(-.101,.090),vec2(-.094,.083)),1.1)
   +pen(seg(v,vec2(-.080,.104),vec2(-.074,.110)),1.0)+pen(seg(v,vec2(-.074,.110),vec2(-.068,.104)),1.0));
 // tower
 float tcut=mix(yb-.01,yt+.07,ss(19.0,21.0,b));
 float tdr=ss(tcut+.004,tcut-.004,yy);
 float sf=fract((yy-yb)*7.2-.06);
 float sband=ss(.30,.38,sf)*ss(.52,.44,sf);
 K+=towM*tdr*(sband*wl(yy*1300.-xx*260.,.85)+pen(tb,1.5)+.9*pen(sdBox(vec2(xx-xb,yy-(yb+.055)),vec2(.0022,.008)),1.1)
   +pen(sdBox(vec2(xx-xb,yy-(yb+.012)),vec2(.005,.012)),1.3)+ss(.0043,.0038,abs(xx-xb))*ss(.0115,.0105,abs(yy-(yb+.012)))*.55);
 float bt2=ss(19.6,20.6,b);
 K+=max(balM,lanM)*bt2*(pen(sdBox(vec2(xx-xb,yy-.043),vec2(.017,.003)),1.5)+pen(sdBox(vec2(xx-xb,yy-.052),vec2(.009,.009)),1.3));
 K+=lanM*bt2*pen(abs(xx-xb)-.003,.9);
 float rf=ss(20.6,21.6,b);
 K+=rf*rwm*wl(yy*1600.,.9);
 K+=rf*(pen(seg(v,vec2(xb-.0125,y0),vec2(xb,y1)),1.3)+pen(seg(v,vec2(xb+.0125,y0),vec2(xb,y1)),1.3));
 K+=rf*pen(length(vec2(xx-xb,yy-y1-.003))-.0025,1.2);
 // ---- act 3: medallions, thread, seal, signature ----
 vec2 md=dp;
 float mr=length(md), mt=atan(md.y,md.x);
 float medM=ss(.086,.084,mr)*mw3;
 L+=medM*(wl(mt*16.+mr*430.+t*.15,.75)*ss(.073,.068,mr)*ss(.028,.032,mr)+wl(mr*520.-mt*8.+t*.1,.75)*ss(.020,.018,mr)*ss(.007,.009,mr));
 K+=mw3*(pen(mr-.086,1.7)+pen(mr-.080,1.)+pen(mr-.026,1.2)+pen(mr-.020,.8)+ss(.0035,.0025,mr));
 float thx=abs(p.x-.245)-.0062;
 float thM=ss(-.247,-.243,p.y)*ss(.247,.243,p.y)*ss(.0008,-.0008,thx);
 float th39=thM*ss(24.4,25.6,b);
 float win=ss(.25,.3,abs(fract(p.y*13.)-.5));
 float thC=th39*win;
 L+=thC*wl(p.y*1500.+p.x*200.,.8)*.9;
 K+=th39*(pen(thx-.0062,1.1)+pen(thx+.0062,1.1));
 thM2=thC;
 float flw=(p.y+.212)-.006*sin((p.x-.30)*60.)*ss(.31,.34,p.x);
 K+=pen(flw,1.2)*ss(.30,.31,p.x)*ss(.462,.452,p.x)*ss(27.4,28.2,b);
 // red seal
 vec2 sdd=(p-vec2(-.375,-.195))/mix(1.3,1.,sat((b-28.55)/.28));
 float srr=length(sdd), stt=atan(sdd.y,sdd.x);
 float slT=ss(28.55,28.72,b);
 float seal=slT*(pen(srr-.045,2.0)+pen(srr-.031,1.2)+pen(srr-.028,.8)+wl(stt*40.,.85)*ss(.036,.035,srr)*ss(.044,.043,srr)+wl(srr*520.-stt*10.+t*.1,.8)*ss(.028,.026,srr)+wl(stt*8.,.9)*ss(.008,.006,srr));
 Rd+=seal*(.72+.28*vn(p*180.+3.));
 // ---- act 5: specimen stamp ----
 float stT=ss(42.45,42.68,b);
 float stSc=mix(1.3,1.,ss(42.45,42.7,b));
 vec2 lq=rot(.20)*(p-vec2(0.,-.01))/stSc;
 float sfr=sdBox(lq,vec2(.262,.052));
 float sfr2=sdBox(lq,vec2(.251,.043));
 Rd+=stT*(pen(sfr,2.4)+pen(sfr2,1.1))*(.55+.45*vn(p*vec2(260.,260.)+.5))*.92;
 // ---- shading ----
 pc=mix(pc,vec3(.78,.85,.72),wash*.34*(.3+.7*press));
 pc=mix(pc,vec3(.52,.40,.30),G*.6);
 pc=mix(pc,vec3(.46,.30,.18),clamp(L,0.,1.)*(1.-press)*.85);
 pc=mix(pc,vec3(.36,.23,.13),clamp(K,0.,1.)*(1.-press)*.92);
 pc=mix(pc,vec3(.075,.20,.155),clamp(L,0.,1.)*press*.95);
 pc=mix(pc,vec3(.04,.09,.075),clamp(K,0.,1.)*press*.97);
 vec3 irid=vec3(.62,.6,.45)+.28*cos(vec3(0.,2.,4.)+p.y*10.+t*.7+sin(p.y*25.+t*.4));
 pc=mix(pc,irid,thM2*(.1+.5*press));
 pc=mix(pc,vec3(.74,.13,.09)*(.85+.25*vn(p*300.)),clamp(Rd,0.,1.));
 float shd=exp(-max(p.x-rollX,0.)*75.)*ss(0.,.002,p.x-rollX);
 pc*=1.-.5*shd*rv;
 float swe=sin(b*.2618);
 float sheen=exp(-pow((dot(p,vec2(.62,.78))-swe*.95)/.11,2.));
 pc*=1.+.10*sheen;
 vec3 col=mix(bg,pc,paper);
 col*=1.+.10*sheen*(1.-paper*.4);
 // lamp glow in act 5
 float lampAmt=ss(40.2,42.2,b)*(.88+.12*sin(t*5.3)*sin(t*2.1));
 vec2 lp2=(p-vec2(-.052,.067))/vec2(.007,.009);
 vec3 warm=vec3(1.,.68,.28);
 float lr=length(p-vec2(-.052,.067));
 col+=warm*lampAmt*(exp(-lr*95.)*1.5+exp(-lr*24.)*.34)*(.2+.8*paper)+warm*lampAmt*exp(-dot(lp2,lp2))*1.6*paper;
 // roller on top
 float rx=(p.x-rollX)/.048;
 float ry=p.y/.46;
 float rM=ss(1.,.96,abs(rx))*ss(1.,.97,abs(ry));
 float nx=clamp(rx,-1.,1.), nz=sqrt(max(0.,1.-nx*nx));
 float rsh=.3+.55*pow(nz,.7)+.55*pow(max(0.,nx*.45+nz*.89),18.)+.2*pow(max(0.,-nx*.3+nz*.9),4.);
 vec3 rcol=vec3(.25,.29,.27)*rsh+vec3(.7,.75,.68)*pow(max(0.,nx*.45+nz*.89),45.)*.85;
 rcol*=.86+.2*vn(vec2(p.y*34.,rx*3.));
 rcol*=1.-.35*ss(.9,.98,abs(ry));
 col=mix(col,rcol,rM*rv);
 O=vec4(col,1.);
}
