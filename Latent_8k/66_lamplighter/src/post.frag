#version 300 es
precision highp float;
precision highp int;
uniform highp sampler2D A[4];
uniform vec4 R;
layout(location=0) out vec4 O;
layout(location=1) out vec4 B;
int n,axis;
ivec2 addr(int size,int block,int slope,int y){
 return ivec2(block*(2*size+1)+size+slope,axis+(y&(n-1)));
}
void main(){
 ivec2 p=ivec2(gl_FragCoord.xy);
 n=int(R.x);
 int k=int(abs(R.y));
 O=B=vec4(0);
 if(k==0){
  for(int a=0;a<2;a++){
   for(int i=0;i<3;i++){
    ivec2 j=ivec2(p.x*3+i,p.y+a*n);
    O+=texelFetch(A[0],j,0)+texelFetch(A[1],j,0);
   }
   p=p.yx;
  }
  return;
 }
 axis=p.y/n*n;
 int x=p.x/(2*k+1),s=p.x%(2*k+1)-k,y=p.y-axis;
 if(R.y>0.){
  if(k==1){
   O=B=texelFetch(A[0],axis==0?ivec2(x,y):ivec2(y,x),0);
   return;
  }
  int h=k/2;
  for(int i=-1;i<=1;i++){
   int u=(s>>1)+i;
   if(abs(u)>h||abs(s-u)>h||((s&1)==1&&i<0))continue;
   ivec2 a=addr(h,x*2,u,y),b=addr(h,x*2+1,s-u,y+u);
   vec4 l=texelFetch(A[0],a,0),r=texelFetch(A[1],b,0);
   float w=(s&1)==1?.5:abs(s)==k?1.:i==0?.75:.125;
   O+=w*(l.a*texelFetch(A[0],b,0)+vec4(l.rgb,0));
   B+=w*(r.a*texelFetch(A[1],a,0)+vec4(r.rgb,0));
  }
 }else if(k==n){
  float m=float(s)/R.x;
  O.a=B.a=(abs(s)==k?.5:1.)/(6.283185*R.x*(1.+m*m));
 }else{
  bool left=(x&1)==0;
  for(int i=-2;i<=2;i++){
   int u=s+i;
   if(abs(u)>k)continue;
   ivec2 a=addr(k*2,x/2,s+u,left?y:y-u),b=addr(k,x^1,u,left?y+s:y-u);
   vec4 l=texelFetch(A[2],a,0),r=texelFetch(A[3],a,0);
   float w=abs(i)==1?.5:i!=0?.125:abs(s)==k?1.:.75;
   if(left){
    vec4 z=texelFetch(A[0],b,0);
    r.rgb=r.rgb*z.a+z.rgb*r.a;
   }else{
    vec4 z=texelFetch(A[1],b,0);
    l.rgb=l.rgb*z.a+z.rgb*l.a;
   }
   O+=w*l;B+=w*r;
  }
 }
}
