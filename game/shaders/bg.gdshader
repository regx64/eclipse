shader_type canvas_item;
// 배경 다섯 겹. 겹마다 카메라를 따라오는 비율이 다르다. 경계의 방에서는 두 지역을 섞는다.
uniform sampler2D sky:filter_linear; uniform sampler2D far:repeat_enable,filter_linear; uniform sampler2D mid:repeat_enable,filter_linear; uniform sampler2D arc:repeat_enable,filter_linear; uniform sampler2D near:repeat_enable,filter_linear;
uniform sampler2D sky2:filter_linear; uniform sampler2D far2:repeat_enable,filter_linear; uniform sampler2D mid2:repeat_enable,filter_linear; uniform sampler2D arc2:repeat_enable,filter_linear; uniform sampler2D near2:repeat_enable,filter_linear;
uniform sampler2D roots:repeat_enable,filter_linear;
uniform vec2 cam=vec2(0.); uniform float mixv=0.; uniform float red=0.; uniform float dim=1.;
vec3 over(vec3 c,vec4 t){return mix(c,t.rgb,t.a);}
void fragment(){
	vec2 p=UV*vec2(1280.,720.),s=vec2(2048.,1152.);
	vec2 a=(p+cam*.15)/s,b=(p+cam*.3)/s,d=(p+cam*.5)/(s*1.25),e=(p+cam*.75)/(s*1.25);
	vec3 c=over(over(over(over(texture(sky,UV).rgb,texture(far,a)),texture(mid,b)),texture(arc,d)),texture(near,e));
	if(mixv>.004){vec3 q=over(over(over(over(texture(sky2,UV).rgb,texture(far2,a)),texture(mid2,b)),texture(arc2,d)),texture(near2,e)); c=mix(c,q,mixv);}
	if(red>.004){float l=dot(c,vec3(.35,.5,.15)); c=mix(c,vec3(l*1.55+.05,l*.42,l*.46),red*.62); c=mix(c,over(c,texture(roots,d)),red);}
	COLOR=vec4(c*dim,1.);
}
