#version 300 es
precision highp float;
uniform vec4 R;
uniform highp sampler2D A;
out vec4 O;
void main(){
 vec2 uv=gl_FragCoord.xy/R.xy,p=uv-.5;
 vec3 c=textureLod(A,uv,texture(A,uv).a).rgb;
 for(float i=2.;i<8.;i++)c+=.051*textureLod(A,uv,i).rgb;
 float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))));
 c=1.-exp(-c*1.54*max(.1,1.-dot(p,p)*1.6));
 O=vec4((sqrt(c)+.063*(grain-.5))*smoothstep(0.,.75,R.z)*(1.-smoothstep(113.,116.,R.z)),1);
}
