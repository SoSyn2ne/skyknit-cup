shader_type spatial;
render_mode cull_disabled,shadows_disabled,unshaded,depth_draw_never;
uniform sampler2D spray:filter_linear_mipmap,repeat_enable;
varying vec3 p;
void vertex(){
	p=VERTEX;
	float tide = TIME*2.+UV2.y*67.;
	VERTEX.x+=sin(tide+UV.y*9.5)*UV.y*.38;
	VERTEX.z+=cos(tide-UV.y*8.1)*UV.y*.27;
}
void fragment(){
	float t=TIME*.34;
	vec2 uv = vec2(UV.x*UV2.x+UV2.y,UV.y*.51-t);
	float rain=texture(spray,uv*vec2(1.33,.57)).r;
	float stream=texture(spray,uv*vec2(.53,.053)+UV2.y).r;
	float bubbles=texture(spray,uv*vec2(2.5,1.37)).r;
	float rime=texture(spray,vec2(uv.x*.42,UV.y*.6-t*.41)).r;
	float clump=.38*rain+.17*bubbles+.32*stream+.13*rime;
	float front=1.-smoothstep(.68,.98,abs(UV.x-.5)*2.+(rain-.46)*.21);
	float roll=smoothstep(.04,.46,UV.y)*smoothstep(.94,.46,UV.y);
	float footprint=smoothstep(.78,1.08,UV.y);
	float hazy=smoothstep(.16,.64,stream);
	float alpha=(.26+.44*hazy+.26*rain)*(.67+.33*front);
	alpha *= smoothstep(.012,.092,1.-abs(UV.x-.5)*2.+(bubbles-.46)*.16);
	vec3 green = vec3(.048,.369,.467);
	vec3 foam=mix(vec3(.21,.69,.93),vec3(1.65,1.94,1.94),smoothstep(.24,.69,rime*.7+bubbles*.3));
	vec3 water=mix(green,foam,smoothstep(.239,.683,clump+.071*roll+.25*footprint));
	ALBEDO = water+vec3(.22,.25,.27)*smoothstep(.73,.87,rain);
	ALPHA = clamp(alpha,0.,1.)*smoothstep(1.,15.,length(VERTEX));
}
