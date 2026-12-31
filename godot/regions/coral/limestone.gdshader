shader_type spatial;
uniform sampler2D tides : filter_linear_mipmap, repeat_enable;
varying vec3 point;
void vertex() {
	point = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment() {
	vec2 bed = vec2(point.x+.73*point.z,point.y);
	float fracture = texture(tides,bed*vec2(.035,.005)).b;
	float vein = texture(tides,bed*vec2(.009,.033)+fracture*.08).b;
	float wet = 1.-smoothstep(0.,14.,point.y+fracture*3.);
	float face = smoothstep(.06,.94,fracture);
	float ledge = smoothstep(.61,.87,vein);
	vec3 rock = COLOR.rgb*(.49+.57*face+.21*vein);
	rock = mix(rock,vec3(.12,.31,.365),ledge*.18);
	rock = mix(rock,vec3(.004,.135,.161),wet*.68);
	ALBEDO = rock;
	ROUGHNESS = .82-.34*wet;
}
