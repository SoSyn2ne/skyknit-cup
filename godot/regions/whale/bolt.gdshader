shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform float seconds;
uniform float power=1.;
void fragment(){
	float w=pow(max(0.,cos(seconds*.97+UV2.x)),6.);
	float glow=.125+w*power;
	ALBEDO=mix(vec3(.344,.63,2.),vec3(1.8,1.91,2.8),glow);
	ALPHA=clamp(glow*(1.-UV.y*UV.y),.026,.95);
}
