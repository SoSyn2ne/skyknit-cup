shader_type spatial;
render_mode unshaded,world_vertex_coords;
uniform vec3 toward_sun;
varying vec3 cheek;
varying float rim;
void vertex(){
	cheek=NORMAL;
	rim=clamp(1.-dot(NORMAL,normalize(CAMERA_POSITION_WORLD-VERTEX)),0.,1.);
}
void fragment(){
	float side=dot(normalize(cheek),toward_sun);
	float q=smoothstep(-.65,.91,side*.76+cheek.y*.6+pow(rim,3.)*.4);
	vec3 base=mix(vec3(.26,.419,.75),vec3(2.48,2.29,2.1),q);
	ALBEDO=base*mix(vec3(.88),COLOR.rgb,.36)+.08*pow(rim,2.);
}
