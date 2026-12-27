shader_type canvas_item;
uniform float vig=.62; uniform vec4 tone:source_color=vec4(.02,.03,.07,1.);
void fragment(){vec2 q=UV-.5; float d=dot(q*vec2(1.15,1.25),q*vec2(1.15,1.25)); COLOR=vec4(tone.rgb,smoothstep(.10,.52,d)*vig);}
