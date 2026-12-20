precision highp float;
out vec4 O;
in float A;

void main(){
 vec2 v=gl_PointCoord-.5;
 O=vec4(A*.355*exp(-17.8*dot(v,v)));
}
