shader_type canvas_item;
// 배경 다섯 겹. 겹마다 카메라를 따라오는 비율이 다르다. 경계의 방에서는 두 지역을 섞는다.
uniform sampler2D sky:filter_linear; uniform sampler2D far:repeat_enable,filter_linear; uniform sampler2D mid:repeat_enable,filter_linear; uniform sampler2D arc:repeat_enable,filter_linear; uniform sampler2D near:repeat_enable,filter_linear;
uniform sampler2D sky2:filter_linear; uniform sampler2D far2:repeat_enable,filter_linear; uniform sampler2D mid2:repeat_enable,filter_linear; uniform sampler2D arc2:repeat_enable,filter_linear; uniform sampler2D near2:repeat_enable,filter_linear;
uniform sampler2D roots:repeat_enable,filter_linear;
uniform vec2 cam=vec2(0.); uniform float mixv=0.; uniform float red=0.; uniform float dim=1.;
vec3 over(vec3 c,vec4 t){return mix(c,t.rgb,t.a);}
vec4 air(vec4 t,vec3 h,float k){return vec4(mix(t.rgb,h,k),t.a);}
void fragment(){
	vec2 p=UV*vec2(1280.,720.),s=vec2(2048.,1152.);
	vec2 a=(p+cam*.15)/s,b=(p+cam*.3)/s,d=(p+cam*.5)/(s*1.25),e=(p+cam*.75)/(s*1.25);
	// 겹마다 하늘빛 안개를 섞어 뒤로 물린다. 밟는 땅과 인물만 또렷하게 남는다
	vec3 h=texture(sky,vec2(.5,.62)).rgb*.90+.008;
	vec3 c=over(over(over(over(texture(sky,UV).rgb,air(texture(far,a),h,.45)),air(texture(mid,b),h,.42)),air(texture(arc,d),h,.40)),air(texture(near,e),h,.46));
	if(mixv>.004){vec3 h2=texture(sky2,vec2(.5,.62)).rgb*.90+.008; vec3 q=over(over(over(over(texture(sky2,UV).rgb,air(texture(far2,a),h2,.45)),air(texture(mid2,b),h2,.42)),air(texture(arc2,d),h2,.40)),air(texture(near2,e),h2,.46)); c=mix(c,q,mixv);}
	if(red>.004){float l=dot(c,vec3(.35,.5,.15)); c=mix(c,vec3(l*1.55+.05,l*.42,l*.46),red*.62); c=mix(c,over(c,texture(roots,d)),red);}
	COLOR=vec4(c*dim,1.);
}
