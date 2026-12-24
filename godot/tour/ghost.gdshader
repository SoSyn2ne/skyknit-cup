shader_type spatial;
render_mode unshaded, depth_draw_never, cull_back;
uniform float opacity = 0.;
void fragment() {
	float rim = pow(1.0-clamp(dot(NORMAL,VIEW),0.,1.),2.2);
	float bands = .5 + .5*cos(VERTEX.y*15. + TIME*6.);
	ALBEDO = mix(vec3(.04,.52,.72),vec3(.65,1.35,1.75),rim);
	ALPHA = opacity*(.155 + .37*rim + .036*bands);
}
