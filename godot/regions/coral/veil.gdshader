shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform sampler2D tides : filter_linear_mipmap, repeat_enable;
uniform float seconds;
void fragment() {
	vec2 uv = UV*vec2(.734,.43);
	float fall = texture(tides,uv-vec2(0.,seconds*.13)).b;
	float strand = texture(tides,vec2(1.79*uv.x,.072*uv.y-.012*seconds)).b;
	float fringe = 1.-abs(2.*UV.x-1.);
	float mist = smoothstep(.74,1.,UV.y);
	float veil = smoothstep(.04,.25,fringe+.41*(strand-.5)+mist*.115);
	ALBEDO = mix(vec3(.021,.39,.64),vec3(1.52,2.,2.),clamp(.33*fall+.64*strand+mist*.3,0.,1.));
	ALPHA = veil*(.43+.4*fall+.174*strand);
}
