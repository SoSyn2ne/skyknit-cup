shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform sampler2D mist: filter_linear_mipmap, repeat_enable;
void fragment(){
	float grain = texture(mist,vec2(UV.x,UV.y*.061-TIME*.026)).x;
	float a = abs(grain-UV.y);
	float foam = (1.-smoothstep(.12,.44,a))*(1.-UV.y);
	ALBEDO = vec3(.62,.77,1.14);
	ALPHA = foam*smoothstep(.17,.54,grain)*.86;
}
