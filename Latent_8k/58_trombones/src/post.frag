#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
 vec2 uv=gl_FragCoord.xy/R.xy,p=(uv-.5)*vec2(1.7778,1.);
 float beat=R.z*2.4;
 vec3 col=texture(A,uv).rgb;
 col+=textureLod(A,uv,4.).rgb*.075;
 // Scuffed, inked title cards
 if(beat<16.||beat>=176.&&beat<184.){
    vec2 z=rot(-.11)*(p-vec2(.385,.196));
    float off=beat<16.?0.:2.;
    float sz=beat<16.?1.12:.9;
    z/=sz;
    for(int i=0;i<2;i++){
      vec2 tex=vec2(.51+z.x,.157-z.y*3.6+.3125*off);
      if(abs(z.y)<.043&&abs(z.x)<.49)
        col=mix(col,i==0?vec3(.11,.03,.044):vec3(1.,.92,.67),texture(B,tex).a);
      z+=vec2(.004,-.009);
    }
    z=rot(-.11)*(p-vec2(.37,.312));
    if(abs(z.y)<.035&&abs(z.x)<.376)
      col=mix(col,vec3(1.,.82,.33),texture(B,vec2(.5+z.x*1.2,.512-z.y*4.5)).a);
 }
 // Scalloped crimson velvet folds, with a matching gold braid.
 if(beat<18.||beat>=78.&&beat<82.||beat>=94.&&beat<98.){
   float open=beat<18.?smoothstep(.1,3.8,beat)+smoothstep(15.,17.,beat):smoothstep(.0,1.45,min(abs(beat-80.),abs(beat-96.)))*1.5;
   float x=abs(p.x)-open*(.83-.58*(p.y+.14)*(p.y+.14));
   if(x>-.023){
     float rib=sin(75.*x+5.*p.y*p.y)+.4*sin(153.*x+3.);
     col=vec3(.38,.022,.075)*(.94+.51*rib)*(.77+.64*p.y);
     if(abs(x+.009)<.006||abs(x-.017)<.002)col=vec3(.99,.64,.19);
   }
 }
 float grain=fract(52.982*fract(dot(gl_FragCoord.xy+floor(R.z*24.),vec2(.06711,.005837))));
 col=col*(1.04-.29*dot(p,p))+.066*(grain-.5);
 float iris=min(beat*.66,(191.81-beat)*.433);
 col*=1.-smoothstep(iris,iris+.013,length(p+vec2(beat<16.?.36:0.,0.)));
 O=vec4(col,1.);
}
