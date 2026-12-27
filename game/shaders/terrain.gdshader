shader_type canvas_item;
// 땅의 속: 가장자리 가까이에만 지역 무늬가 비치고 깊어지면 먹으로 가라앉는다
uniform sampler2D sdf:filter_linear; uniform sampler2D deep:repeat_enable,filter_linear_mipmap; uniform sampler2D deep2:repeat_enable,filter_linear_mipmap;
uniform vec2 size=vec2(1.); uniform vec3 tint:source_color=vec3(.2,.22,.4); uniform float eye=0.; uniform float red=0.; varying float vt;
void fragment(){
	vec3 s=texture(sdf,UV).rgb; float d=(s.r*255.-128.)/28.; float a=smoothstep(-.03,.05,d); vec2 p=UV*size/512.;
	vec4 t=mix(texture(deep,p),texture(deep2,p),s.b); float k=smoothstep(.45,1.5,d)*(1.-smoothstep(2.4,4.4,d));
	vec3 c=mix(vec3(.018,.021,.036),tint,.16*(1.-smoothstep(.2,3.2,d)))+t.rgb*t.a*k*.26; c=mix(c,vec3(c.r*1.5+.01,c.g*.5,c.b*.55),red);
	if(s.g>.9){a*=mix(1.,.30+.10*sin(TIME*2.+p.x*20.),eye); c+=vec3(.10,.08,.18)*eye;}
	COLOR=vec4(c,a);
}
