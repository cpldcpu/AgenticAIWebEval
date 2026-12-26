(async()=>{
let D=document,M=Math,W=2560,H=1440,N=115.2,L=19.2,X=3553,i,j,t
if(window.CAPW){W=CAPW;H=CAPH} //DEV
D.body.innerHTML=`<style>*{margin:0;overflow:hidden;font:1.5vw Georgia;color:#fff;background:#000}canvas,p{position:fixed;width:100%;height:100%;object-fit:contain}p{background:0;text-align:center;line-height:170vh}</style><canvas id=C width=${W} height=${H}></canvas><p id=P>BURNING GLASS`
await new Promise(r=>setTimeout(r,50))

// the pictures that the light has to draw
let picture=i=>{
 let k=D.createElement('canvas'),g=k.getContext('2d'),T=6.2832,C=M.cos,S=M.sin,j,u
 k.width=k.height=512;g.scale(.5,.5);g.fillRect(0,0,1024,1024)
 g.lineCap=g.lineJoin='round';g.strokeStyle='#fff'
 // glowing line, faint inside
 let ink=(p,w=11,f='#1c1c1c')=>{g.fillStyle=f;g.fill(p);g.lineWidth=w;g.stroke(p)},
 path=(s,w,f)=>ink(new Path2D(s),w,f),
 line=(pts,w=8)=>{g.beginPath();for(let p of pts)g.lineTo(...p);g.lineWidth=w;g.stroke()},
 disc=(x,y,r,w)=>{g.beginPath();g.arc(x,y,r,0,T);w?(g.lineWidth=w,g.stroke()):(g.fillStyle='#fff',g.fill())},
 range=(a,b,n,f)=>[...Array(n+1)].map((_,j)=>f(a+(b-a)*j/n)),
 wave=(x0,x1,y,h,l,p,w)=>line(range(x0,x1,99,x=>[x,y+h*S(x/l+p)]),w),
 text=(s,y,font,w,f='#222')=>{g.font=font;g.textAlign='center';g.fillStyle=f;g.fillText(s,512,y);if(w)g.lineWidth=w,g.strokeText(s,512,y)}
 if(!i){
  text('BURNING',450,'bold 172px Georgia',10)
  text('GLASS',655,'bold 172px Georgia',10)
  wave(215,809,755,13,34,0,9)
 }
 // two koi, each bent round a circle: s runs from the nose to the tail, w across the body
 if(i==1)for(let a0 of[0,3.1416]){
  let q=(s,w)=>[512+(268-w)*C(a0-s/250),512+(268-w)*S(a0-s/250)],
  half=s=>72*M.pow(S(M.min(1,(s+22)/350)*3.1416),.62)+9
  g.beginPath()
  for(let p of[q(-30,0),...range(0,310,40,s=>q(s,half(s))),...range(310,0,40,s=>q(s,-half(s)))])g.lineTo(...p)
  g.closePath();g.fillStyle='#1c1c1c';g.fill();g.lineWidth=11;g.stroke()
  for(u of[-1,1]){
   line(range(0,1,20,t=>q(306+150*t,u*(half(310)*(1-t)+72*t*t+12*t+9*S(t*3)))),10)
   line(range(0,1,20,t=>q(456-52*S(t*1.5708),u*93*(1-t))),8)
   for(j of[.3,.62])line(range(0,1,12,t=>q(322+115*t,u*j*84*t*t)),5)
   line(range(0,1,16,t=>q(92+80*t,u*(half(92+80*t)+62*S(t*2.6)))),8)
   line(range(0,1,8,t=>q(116+44*t,u*(half(116)+40*t))),5)
   disc(...q(30,u*25),9)
  }
  line(range(-32,32,12,w=>q(72-w*w/65,w*1.5)),7)
  line(range(100,290,16,s=>q(s,0)),7)
  for(j=0;j<5;j++)for(u of[-1,1])line(range(-.9,.9,8,t=>q(122+j*34+13*C(t*1.7),u*half(122+j*34)*.5+17*t)),5)
 }
 if(i==2){
  path('M495 175V640H215C330 520 445 390 495 175Z')
  path('M535 230C730 350 815 495 815 640H535Z')
  path('M180 692H860C792 795 750 808 690 808H335C275 800 232 758 180 692Z')
  path('M515 130V692');path('M515 132L610 155L515 188',8)
  for(j=0;j<3;j++)wave(120+j*55,905-j*55,858+j*52,15,37,j*2,13-j*2)
  disc(830,190,52,11)
  for(j=0;j<12;j++)u=j*T/12,line([[830+74*C(u),190+74*S(u)],[830+(j%2?100:122)*C(u),190+(j%2?100:122)*S(u)]],7)
 }
 // a gull seen from below; picture 6 has the wings bent down
 if(i==3||i==6){
  let p=+(i==6)
  g.translate(512,512);g.scale(.76,.76)
  for(u of[1,-1]){
   let X=x=>u*x*(1-.12*p*x/440),Y=(x,y)=>y+p*x*x/1900,
   d='M28 -48C100 -125 170 -135 225 -100C300 -62 370 -30 445 70C385 40 350 42 322 35Q315 75 270 48Q250 95 212 62Q185 108 152 72Q125 116 94 76Q70 100 30 66'
   path(d.replace(/(-?\d+) (-?\d+)/g,(_,x,y)=>X(+x)+' '+Y(+x,+y)))
   for(j=0;j<5;j++)line(range(0,1,10,t=>[X(70+j*62+t*(34+j*9)),Y(70+j*62+t*(34+j*9),-62+j*12+t*(84+j*5)-17*S(t*3))]),5)
   line(range(0,1,20,t=>[X(34+385*t),Y(34+385*t,-22-62*S(t*3.1416)+78*t*t*t)]),6)
  }
  path('M0 -150C34 -140 40 -100 34 -60C52 0 46 70 20 128H-20C-46 70 -52 0 -34 -60C-40 -100 -34 -140 0 -150Z')
  path('M-12 -148L0 -200L12 -148',9)
  path('M-20 128L-78 232Q0 262 78 232L20 128',10)
  for(j=-2;j<3;j++)line([[j*7,140],[j*28,234]],5)
  disc(-16,-116,7);disc(16,-116,7)
 }
 if(i==4){
  g.translate(77,77);g.scale(.85,.85)
  path('M470 205C285 235 180 400 215 560C255 735 465 820 620 720C480 735 350 640 335 500C320 365 370 260 470 205Z',11,'#242424')
  let star=([x,y,r])=>path(`M${x} ${y-r}Q${x} ${y} ${x+r*.72} ${y}Q${x} ${y} ${x} ${y+r}Q${x} ${y} ${x-r*.72} ${y}Q${x} ${y} ${x} ${y-r}Z`,6,'#fff'),
  c=[[575,205,42],[700,290,60],[640,420,36],[790,440,48],[745,590,34],[870,650,52]]
  line(c.map(([x,y])=>[x,y]),4)
  for(let s of[...c,[180,210,30],[870,170,26],[520,330,18],[500,540,22],[150,760,34],[420,880,26],[660,850,40],[840,820,20],[120,420,18],[905,330,18]])star(s)
 }
 if(i==5){
  text('LATENT',495,'900 196px Arial Black',10)
  text('Claude Sonnet 5.6',650,'italic bold 92px Georgia',0,'#fff')
  wave(240,784,740,13,34,1,9)
 }
 return g.getImageData(0,0,512,512).data
}

// for a picture I, find the periodic lens phi that sends even sunlight x to x+grad(phi):
// det(1+Hess phi)=1/I(x+grad phi), solved by fixed point with a Poisson step. Runs in a worker
let solver=px=>{
 let fft=(re,im,n,sg)=>{
  let tr=new Float64Array(n),ti=new Float64Array(n),co=new Float64Array(n),si=new Float64Array(n),i,j,k,l,p,o
  for(i=0;i<n;i++)co[i]=Math.cos(6.283185307179586*i/n),si[i]=sg*Math.sin(6.283185307179586*i/n)
  for(p=0;p<2;p++)for(o=0;o<n;o++){
   let s=p?n:1,b=p?o:o*n
   for(i=j=0;i<n;i++){tr[j]=re[b+i*s];ti[j]=im[b+i*s];for(k=n/2;j&k;k/=2)j^=k;j|=k}
   for(l=2;l<=n;l*=2)for(i=0;i<n;i+=l)for(j=0;j<l/2;j++){
    let wr=co[j*n/l],wi=si[j*n/l],x=i+j,y=x+l/2,vr=tr[y]*wr-ti[y]*wi,vi=tr[y]*wi+ti[y]*wr
    tr[y]=tr[x]-vr;ti[y]=ti[x]-vi;tr[x]+=vr;ti[x]+=vi
   }
   for(i=0;i<n;i++)re[b+i*s]=tr[i],im[b+i*s]=ti[i]
  }
 }
 let level=(n,phi,stages)=>{
  let K=n*n,m=n-1,re=new Float64Array(K),im=new Float64Array(K),lam=new Float64Array(K),f=new Float64Array(K),i,x,y,q=512/n
  for(i=0;i<K;i++)lam[i]=2*Math.cos(6.283185307179586*(i%n)/n)+2*Math.cos(6.283185307179586*(i/n|0)/n)-4
  lam[0]=1
  for(let [blur,its,w] of stages){
   let s=blur*n/512,mean=0,cc=1
   for(i=0;i<K;i++)x=i%n*q,y=(i/n|0)*q,re[i]=(px[(y*512+x)*4]+px[((y+q-1)*512+x+q-1)*4])/510,im[i]=0
   fft(re,im,n,-1)
   for(i=0;i<K;i++){let g=Math.exp(i&&s*s/2*lam[i]);re[i]*=g;im[i]*=g}
   fft(re,im,n,1)
   for(i=0;i<K;i++)f[i]=.14+re[i]/K,mean+=f[i]
   for(i=0;i<K;i++)f[i]=mean/K/f[i]
   while(its--){
    let sum=0
    for(y=0;y<n;y++){
     let r=y*n,u=((y+1)&m)*n,d=((y-1)&m)*n
     for(x=0;x<n;x++){
      let a=(x+1)&m,b=(x-1)&m,p=phi[r+x],X=x+(phi[r+a]-phi[r+b])/2,Y=y+(phi[u+x]-phi[d+x])/2,
      ix=Math.floor(X),iy=Math.floor(Y),fx=X-ix,fy=Y-iy,x0=ix&m,x1=(ix+1)&m,y0=(iy&m)*n,y1=((iy+1)&m)*n,
      xx=1+phi[r+a]+phi[r+b]-2*p,yy=1+phi[u+x]+phi[d+x]-2*p,xy=(phi[u+a]+phi[d+b]-phi[d+a]-phi[u+b])/4
      sum+=re[r+x]=Math.sqrt(xx*xx+yy*yy+2*xy*xy+2*cc*((f[y0+x0]*(1-fx)+f[y0+x1]*fx)*(1-fy)+(f[y1+x0]*(1-fx)+f[y1+x1]*fx)*fy))
     }
    }
    sum/=K;cc*=(2/sum)**2
    for(i=0;i<K;i++)re[i]-=sum,im[i]=0
    fft(re,im,n,-1)
    for(i=0;i<K;i++)re[i]/=lam[i],im[i]/=lam[i]
    re[0]=im[0]=0
    fft(re,im,n,1)
    for(i=0;i<K;i++)phi[i]=(1-w)*phi[i]+w*re[i]/K
   }
  }
  return phi
 }
 let a=level(256,new Float64Array(65536),[[8,25,.9],[2.4,35,.8]]),b=new Float64Array(262144),d=new Float32Array(524288),x,y
 // to full size, then a few more steps there
 for(y=0;y<512;y++)for(x=0;x<512;x++){
  let q=(y>>1)*256,t=((y+1>>1)&255)*256,l=x>>1,m=(x+1>>1)&255
  b[y*512+x]=a[q+l]+a[q+m]+a[t+l]+a[t+m]
 }
 level(512,b,[[1.2,12,.7]])
 // the shift of every ray, in pictures
 for(y=0;y<512;y++)for(x=0;x<512;x++){
  let i=y*512+x
  d[2*i]=(b[y*512+((x+1)&511)]-b[y*512+((x-1)&511)])/1024
  d[2*i+1]=(b[((y+1)&511)*512+x]-b[((y-1)&511)*512+x])/1024
 }
 return d
}
let url=URL.createObjectURL(new Blob(['onmessage=e=>postMessage(('+solver+')(e.data))'])),
lenses=[0,1,2,3,4,5,6].map(i=>new Promise(r=>{let w=new Worker(url);w.onmessage=e=>{r(e.data);w.terminate()};w.postMessage(picture(i))}))

let gl=C.getContext('webgl2'),Q=[],Y=[],FB=gl.createFramebuffer(),U=new Float32Array(80),V
gl.getExtension('EXT_color_buffer_float');gl.getExtension('OES_texture_float_linear')
let sh=SCENE_SRC
for(i=0;i<2;i++){
 let p=Q[i]=gl.createProgram()
 ;[i?'void main(){gl_Position=vec4(gl_VertexID%2*4-1,gl_VertexID/2*4-1,0,1);}':'#define PASS 0\n'+sh,'#define PASS '+(i+1)+'\n'+sh].map((s,k)=>{
  let h=gl.createShader(35633-k);gl.shaderSource(h,'#version 300 es\n'+s);gl.compileShader(h);gl.attachShader(p,h)
  if(!gl.getShaderParameter(h,35713))console.error(i,k,gl.getShaderInfoLog(h)) //DEV
 })
 gl.linkProgram(p)
}
// units 0..6 lenses, 7 caustic, 8 caustic of the walls
let tex=(unit,size,levels,format,wrap)=>{
 gl.activeTexture(33984+unit);gl.bindTexture(X,Y[unit]=gl.createTexture())
 gl.texStorage2D(X,levels,format,size,size)
 gl.texParameteri(X,10241,levels>1?9987:9729)
}
// the driver compiles while the score is written
gl.flush()

// ---- the music: a barcarolle in D, 48 bars of 6/8, 2.4 s each
let bar=2.4,e=bar/6,notes=[],
// melody, one letter per eighth, in steps of the D major scale
A='2.34..5..4.25..7.51..4..2.34.76..4.23.45.34..1..',
mel='........................2.....5.....6.....4.....'+A+A+'7..9..7.85..9..7.46..8..9.a9.7a..7.58..a.88..6.4'+'5.....4.....3.....2.....5..7..4..2..3..5..1..6..'+'2.34..5..4.25..7.51..4..2.34.76..4.24.65.67.....',
chords='ddgdbgaadbgadfgadbgadfgabgdabgeagdebgdeadbgadfad'
for(i=0;i<288;i++)if(mel[i]!='.'){
 for(j=1;mel[i+j]=='.'&&j<6;j++);
 notes.push([i*e,[74,76,78,79,81,83,85,86,88,90,91,93][parseInt(mel[i],36)],j*e])
}

let music=()=>{
 let S=32e3,T=M.round(N*S),au=new AudioBuffer({length:T,sampleRate:S,numberOfChannels:2}),
 l=au.getChannelData(0),r=au.getChannelData(1),a=new Float32Array(T),b=new Float32Array(T),rnd=M.random,i,j,k,s,
 f=m=>6.2832*440*2**((m-69)/12)/S,
 out=(i,y,p,w)=>{l[i]+=y*(1-p);r[i]+=y*p;a[i]+=y*w*(1.1-p);b[i]+=y*w*(.1+p)},
 // a struck or plucked note
 pluck=(t,m,v,p,decay=2.4,h=2,w=.45)=>{
  let o=f(m),s=t*S|0,k,x
  for(k=0;k<S*2.2&&s+k<T;k++)x=k/S,out(s+k,v*M.min(1,k/90,(S*2.2-k)/2e3)*M.exp(-x*decay)*(M.sin(o*k)+.4*M.sin(o*h*k)*M.exp(-x*3)+.15*M.sin(o*(h+1)*k)*M.exp(-x*7)),p,w)
 }
 for(j=0;j<48;j++){
  let c=chords[j],root={d:62,b:59,g:55,a:57,f:54,e:52}[c],third=root+('bfe'.includes(c)?3:4),
  tri=[root,third,root+7,root+12],sec=j/8|0,t0=j*bar,night=sec==4
  // harp: up and down the chord
  for(i=0;i<6;i++)if(!night||i%3==0||j%2&&i==5)pluck(t0+i*e,tri[[0,1,2,3,2,1][i]]+(night?12:0),.075*(i%3?.8:1)*(sec?1:.8),.3+.08*i)
  if(sec==3||sec==5&&j<46)for(i=0;i<6;i++)pluck(t0+i*e+.02,tri[[2,1,3,1,2,3][i]]+12,.028,.8-.1*i,3.5)
  // pad: the chord, three slow voices that beat
  for(let [n,m] of[root,third,root+7].entries()){
   let o=f(m),s=t0*S|0,p=.2+.3*n
   for(k=0;k<S*(bar+.8)&&s+k<T;k++){let x=k/S;out(s+k,(M.sin(o*k)+M.sin(o*1.004*k+n)+.25*M.sin(o*2.001*k))*(night?.022:.017)*M.min(1,x/.8,(bar+.8-x)/.8),p,.55)}
  }
  // bass on both beats
  if(j>7)for(i=0;i<(night?1:2);i++){
   let o=f((root>57?root-24:root-12)+(i?7:0)-(i&&root>52?12:0)),s=(t0+i*bar/2)*S|0
   for(k=0;k<S*1.15&&s+k<T;k++){let x=k/S;out(s+k,M.sin(o*k+.5*M.sin(o*k)*M.exp(-x*3))*.095*M.min(1,x*90,(1.15-x)*8)*M.exp(-x*.9),.5,.08)}
  }
 }
 // the melody: a soft voice; at night, bells
 for(let [t,m,d] of notes){
  let sec=t/(bar*8)|0,o=f(m),s=t*S|0,k,ph=0
  if(sec==4){pluck(t,m,.14,.6,1.1,2.76,.85);continue}
  if(!sec){pluck(t,m,.11,.55,1.2,2,.8);continue}
  for(k=0;k<S*(d+.3)&&s+k<T;k++){
   let x=k/S
   ph+=o*(1+.004*M.sin(x*31)*M.min(1,x*2))
   out(s+k,(M.sin(ph)+.22*M.sin(2*ph)+.07*M.sin(3*ph))*.105*M.min(1,x/.07,(d+.3-x)/.3)*(1-.25*M.min(1,x)),.45,.45)
  }
  pluck(t,m+12,.03,.7,4)
  if(sec==2||sec==5)pluck(t,m-12,.05,.35,1.5,3)
 }
 // water: a wash at every turn of the story
 for(j=0;j<6;j++){
  let s=M.max(0,j*L-2.2)*S|0,y=0,z=0
  for(k=0;k<S*5&&s+k<T;k++){
   let x=k/S,en=M.sin(M.PI*x/5)**3
   y+=(rnd()-.5-y)*(.02+.06*en);z+=(y-z)*.25
   out(s+k,(y-z*.3)*en*.13,.5+.4*M.sin(x*.9+j),.3)
  }
 }
 // reverb: eight damped delays per side
 for(j=0;j<2;j++){
  let I=j?b:a,O=j?r:l,q=[1557,1789,2111,2399,2833,3297,3821,4453].map(n=>[new Float32Array(n+j*37),0]),y=[]
  for(i=0;i<T;i++){
   s=0
   for(k=8;k--;)s+=y[k]=q[k][0][i%q[k][0].length]
   for(k=8;k--;)q[k][0][i%q[k][0].length]=I[i]*.14+(q[k][1]+=(y[k]-s/4-q[k][1])*.6)*.93
   O[i]+=(y[0]-y[1]+y[2]-y[3]+y[4]-y[5])*.75
  }
  for(i=0;i<T;i++)O[i]=M.tanh(O[i]*2.9)*.92*M.min(1,(T-i)/S/2.5)
 }
 return au
}

// ---- the picture at second t
let sm=(a,b,x)=>{x=M.min(M.max((x-a)/(b-a),0),1);return x*x*x*(x*(x*6-15)+10)},
// eye: second, x, y, z, turn, pitch
CAM=[[0,.5,1.2,1.8,-.2,-.5],[10,0,2.75,.42,0,-1.4],[15.6,0,2.7,.25,.03,-1.48],[19,-.9,1.3,1.4,.55,-.45],
[25,0,2.75,.6,0,-1.33],[34.2,0,2.7,.2,0,-1.5],[38,1.3,.8,1.2,-.7,-.22],
[44,.2,2.85,.9,-.07,-1.27],[53.4,0,2.75,.35,0,-1.45],[57.2,-.5,.7,1.1,.45,.72],
[63,0,2.75,.45,0,-1.4],[72.8,-.2,2.65,.6,.08,-1.32],[76.2,-1.3,1,.9,.8,-.35],
[79,.3,.6,1,-.2,.92],[82.6,0,2.75,.45,0,-1.4],[93,0,2.7,.3,-.06,-1.47],
[97.5,.9,.95,1.5,-.5,-.4],[104,0,2.75,.45,0,-1.4],[N,0,2.8,.2,0,-1.53]],
// per part: sun, night, shade of the water, sky
COL=[[1,.6,.5,0,.055,.062,.13,.8,.46,.52],[.92,.76,.52,0,.035,.105,.17,.25,.45,.8],[.95,.87,.68,0,.04,.13,.19,.2,.45,.85],
[1.35,.54,.24,0,.11,.04,.09,.9,.32,.3],[.27,.43,.76,1,.006,.02,.06,.01,.022,.06],[.58,.64,.8,.7,.012,.04,.09,.04,.07,.17]],
cam=x=>{
 let i=0;while(i<CAM.length-2&&x>CAM[i+1][0])i++
 let a=CAM[i],b=CAM[i+1],h=b[0]-a[0],u=M.min(M.max((x-a[0])/h,0),1),u2=u*u,u3=u2*u,
 sl=(k,j)=>{let p=CAM[M.max(k-1,0)],n=CAM[M.min(k+1,CAM.length-1)],c=CAM[k];return(c[j]-p[j])*(n[j]-c[j])<=0?0:(n[j]-p[j])/(n[0]-p[0])}
 return[1,2,3,4,5].map(j=>(2*u3-3*u2+1)*a[j]+(u3-2*u2+u)*h*sl(i,j)+(3*u2-2*u3)*b[j]+(u3-u2)*h*sl(i+1,j))
},
// turn, size and place of the picture in part i, u seconds in
motion=(i,u)=>[
 [0,.95+.004*u,0,0],
 [(u-9)*.13,1.08,0,0],
 [.05*M.sin(u*1.25),1,.004*u-.04,.012*M.sin(u*2.1)],
 [.5,1.05,.007*u-.066,.05-.005*u],
 [(9-u)*.035,1.08,0,0],
 [0,.97+.002*u,0,0]][i],
drop=(i)=>(i*.618034)%1,
uni=(p,n)=>gl.getUniformLocation(p,n),
fr=x=>{
 t=x
 let part=M.min(5,x/L|0),u=x-part*L,last=part==5,
 s=sm(part?1.2:4,part?6.4:9.6,u)*(last?1:1-sm(15,19,u)),
 calm=sm(part?1.8:4.5,part?7.4:10.6,u)*(last?1:1-sm(14.2,18.4,u)),
 [th,z,ox,oy]=motion(part,u),c=M.cos(th),sn=M.sin(th),
 // the gull beats its wings
 flap=part==3?.5-.5*M.cos(u*2.4):0,
 k=cam(x),col=COL[part],nxt=COL[M.min(part+1,5)],prv=COL[M.max(part-1,0)],
 mix=j=>{let v=col[j];if(u<3)v+=(prv[j]-v)*(1-sm(-3,3,u));if(u>L-3&&!last)v+=(nxt[j]-v)*sm(L-3,L+3,u);return v},
 A=part==3?3:part,i
 U.fill(0)
 U.set([W,H,x,2048, c/z,-sn/z,sn/z,c/z, c*z,sn*z,-sn*z,c*z, c/z,-sn/z,sn/z,c/z, c*z,sn*z,-sn*z,c*z, ox,oy,ox,oy, s*(1-flap),s*flap,1-.945*calm,1,
  k[0],k[1],k[2],1.5, k[3],k[4],H<1080?640:896,sm(0,3,x)*(1-sm(N-3,N,x)),
  mix(0),mix(1),mix(2),mix(3), mix(4),mix(5),mix(6),0, mix(7),mix(8),mix(9),0])
 // the last eight notes fall as drops
 let n=0;while(n<notes.length&&notes[n][0]<=x)n++
 for(i=0;i<8&&i<n;i++){
  let [at,m]=notes[n-1-i]
  U.set([.16+(m-74)*.036,.18+.64*drop(n-1-i),x-at,.0042],48+i*4)
 }
 let g=U[34],p=Q[0],keep=U.slice()
 gl.useProgram(p);gl.enable(3042);gl.blendFunc(1,1)
 // lenses of this part
 gl.uniform1iv(uni(p,'B'),[A,part==3?6:A,9,10])
 let draw=(unit,size,grid,shift,mask,wipe)=>{
  U[3]=size;U[34]=grid;U[27]=shift
  gl.uniform4fv(uni(p,'R'),U)
  gl.bindFramebuffer(36160,FB);gl.framebufferTexture2D(36160,36064,X,Y[unit],0);gl.viewport(0,0,size,size)
  gl.colorMask(1,1,1,1);wipe&&gl.clear(16384)
  gl.colorMask(...mask,0)
  gl.drawArrays(4,0,grid*grid*6)
 }
 // the walls get their own net that never comes to rest
 U[24]=U[25]=0;U[26]=.85;U[2]=x*.8+40
 draw(8,512,256,1,[1,1,1],1)
 U.set(keep)
 // three colours bend a little differently
 for(i=0;i<3;i++)draw(7,2048,g,[.978,1,1.022][i],[!i,i==1,i==2],!i)
 gl.colorMask(1,1,1,1);gl.disable(3042)
 for(i=7;i<9;i++)gl.activeTexture(33984+i),gl.generateMipmap(X)
 p=Q[1];gl.useProgram(p);gl.bindFramebuffer(36160,null);gl.viewport(0,0,W,H)
 gl.uniform4fv(uni(p,'R'),U)
 gl.uniform1iv(uni(p,'B'),[A,part==3?6:A,7,8])
 gl.drawArrays(4,0,3)
}
// a texture that is being written must not be read: the caustic pass samples lenses only
let au=window.CAP&&!window.AUD?0:music(),lens=await Promise.all(lenses)
for(i=0;i<7;i++){
 tex(i,512,1,33328)
 gl.texSubImage2D(X,0,0,0,512,512,33319,5126,lens[i])
}
tex(7,2048,12,34842)
tex(8,512,10,34842)
gl.activeTexture(33993)

window.TT=N;window.fr=fr;window.cv=C;window.gl=gl;window.audio=au //DEV
if(window.CAP)return //DEV

// time a heavy frame and take the resolution that this GPU can hold
let n=+location.hash.slice(1),play=async()=>{
 P.onclick=0
 C.height=H=n;C.width=W=M.round(H*16/9)
 D.body.requestFullscreen().catch(()=>0);P.style.cursor='none';P.textContent=''
 let due=FRAME_PACER(),ac=new AudioContext(),sc=ac.createBufferSource()
 sc.buffer=au;sc.connect(ac.destination)
 await ac.resume();sc.start();let s=performance.now()
 let loop=now=>{
  // the audio clock moves in steps, the display clock does not
  let x=(now-s)/1e3
  if(x<N){if(due(now))fr(x);requestAnimationFrame(loop)}
  else{ac.close();P.style.cursor='';title()}
 }
 requestAnimationFrame(loop)
},title=()=>{fr(12);P.textContent='CLICK TO PLAY '+n+'p';P.onclick=play}
if(!n){
 for(i=5;i--;){n=performance.now();fr(8);gl.readPixels(0,0,1,1,6408,5121,new Uint8Array(4));n=performance.now()-n}
 n=n<9?1440:n<18?1080:n<35?720:540
}
title()
})()
