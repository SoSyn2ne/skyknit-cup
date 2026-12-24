shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;
uniform float seconds=0.;
void fragment(){
	float across=1.-abs(UV.y);
	float beat=pow(max(0.,.5+.5*cos((UV.x*2.6-seconds*.61+COLOR.b)*6.283185)),2.);
	float segment=smoothstep(.0,.1,UV.x)*(1.-smoothstep(.88,1.,UV.x));
	ALBEDO=mix(vec3(.91,1.55,2.19),vec3(2.3,1.9,.89),COLOR.r);
	ALPHA=smoothstep(.015,.62,across)*(.17+.73*beat)*segment*smoothstep(4.,19.,length(VERTEX));
}
