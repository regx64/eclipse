shader_type canvas_item;
uniform vec4 tint:source_color=vec4(.10,.42,.42,.40); uniform vec4 line:source_color=vec4(.75,1.,.94,.9); uniform vec2 size=vec2(1.);
void fragment(){
	vec2 p=UV*size; float w=sin(p.x*.021+TIME*1.6)*3.+sin(p.x*.047-TIME*1.1)*2.; float y=p.y-8.-w; float dp=clamp(y/520.,0.,1.);
	float c=sin(p.x*.018+p.y*.03+TIME*.7)*sin(p.x*.031-p.y*.021-TIME*.5); vec4 o=tint; o.rgb=mix(o.rgb*1.35,o.rgb*.35,dp)+max(c-.55,0.)*.25*(1.-dp); o.a=mix(tint.a,.72,dp);
	float l=1.-smoothstep(.8,2.4,abs(y)); o=mix(o,line,l*(.6+.4*sin(p.x*.05+TIME))); o.a*=smoothstep(-1.5,.5,y); COLOR=o;
}
