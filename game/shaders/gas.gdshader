shader_type canvas_item;
uniform sampler2D mask:filter_linear; uniform vec2 size=vec2(1.);
float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.54);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void fragment(){vec2 p=UV*size; float m=texture(mask,UV).r; float q=n(p*.012+vec2(TIME*.25,TIME*-.12))*.6+n(p*.031-vec2(TIME*.3,TIME*.2))*.4; COLOR=vec4(mix(vec3(.24,.30,.10),vec3(.74,.80,.36),q),m*smoothstep(.25,.75,q)*.62);}
