shader_type canvas_item;
uniform float flash=0.; uniform vec4 col:source_color=vec4(1.); uniform float ink=0.;
void fragment(){vec4 c=texture(TEXTURE,UV)*COLOR; c.rgb=mix(c.rgb,col.rgb,flash); c.rgb=mix(c.rgb,vec3(.02,.02,.04),ink); COLOR=c;}
