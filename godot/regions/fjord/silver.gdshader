shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled;
uniform sampler2D mist : filter_linear_mipmap, repeat_enable;
void fragment(){
	vec2 uv = vec2(UV.x*.72,UV.y*.21-TIME*.29);
	float veil = texture(mist,uv).x;
	float ripples = texture(mist,uv*2.7).x;
	float flank = abs(UV.x*2.-1.);
	float comb = texture(mist,vec2(UV.x*2.,UV.y*.017-TIME*.026)).r;
	float opacity = smoothstep(.085,.31,1.-flank+(comb-.5)*.46+(veil-.5)*.29);
	opacity *= (.5+.53*smoothstep(.25,.6,comb))*smoothstep(-.12,-.05,UV.y);
	opacity *= (.48+veil*.6)*(1.-smoothstep(.88,1.,UV.y)*.4);
	ALBEDO = mix(vec3(.124,.298,.596),vec3(1.1,.95,.96),clamp(.42*veil+.44*ripples+.25*comb+.21*UV.y,0.,1.));
	ALPHA = opacity;
}
