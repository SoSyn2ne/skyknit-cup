shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;

uniform sampler2D field : filter_linear_mipmap, repeat_enable;
uniform float seconds;
void fragment(){
	vec2 uv=vec2(UV.x*.26,UV.y*.66-seconds*.25);
	float splash=texture(field,uv+vec2(UV2.x,.0)).r;
	float froth=texture(field,vec2(uv.x,.26*uv.y)*2.3).r;
	float edge=smoothstep(.01,.13,UV.x)*(1.-smoothstep(.87,.994,UV.x));
	float fade=1.-smoothstep(.46,.968,UV.y);
	vec3 spray=mix(vec3(.12,.83,1.),vec3(2.02,2.,1.92),smoothstep(.29,.63,.47*froth+.64*splash));
	ALBEDO=spray;
	ALPHA=(.31+.58*froth+.21*splash)*edge*fade;
}
