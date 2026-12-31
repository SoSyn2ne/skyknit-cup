shader_type spatial;
render_mode cull_disabled;
uniform float seconds;
void vertex() {
	// The fin stroke travels from the shoulders out to the wing tips.
	float u = smoothstep(3.,30.,abs(VERTEX.x));
	float phase = seconds*1.81 - .047*abs(VERTEX.x) - VERTEX.z*.043;
	VERTEX.y += (sin(phase)*8.1+1.25)*u;
	VERTEX.x *= 1.-.09*u*(1.-cos(phase));
	VERTEX.x += smoothstep(9.,31.,VERTEX.z)*sin(phase*1.42)*3.7;
	NORMAL = normalize(NORMAL+vec3(-sign(VERTEX.x)*.42*u*sin(phase)*NORMAL.y,0.,0.));
}
void fragment() {
	ALBEDO = COLOR.rgb;
	float spots = step(.7,COLOR.g)*(1.-step(.29,COLOR.r));
	EMISSION = COLOR.rgb*(.115+.89*spots);
	ROUGHNESS = .52;
}
