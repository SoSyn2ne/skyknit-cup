shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,shadows_disabled;
uniform sampler2D spore: filter_linear_mipmap, repeat_enable;
void fragment(){
	vec2 drift = vec2(UV.x*1.3,UV.y*.21-TIME*.24);
	float n = texture(spore,drift).r;
	float v = texture(spore,drift*3.).x;
	float lace = n*.6+v*.4;
	float d = abs(UV.x-.5)*2.;
	ALBEDO=mix(vec3(.16,.68,.88),vec3(1.17,1.47,1.43),smoothstep(.19,.68,lace+UV.y*.13));
	ALPHA=smoothstep(.018,.23,1.-d+(n-.5)*.38)*(.2+.85*lace);
}
