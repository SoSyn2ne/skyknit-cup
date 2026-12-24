shader_type spatial;
render_mode cull_disabled;

// Project in the moving shoulder's own plane, so the inlay follows the flight
// feathers and never floats above the wing or shows up in a scalloped gap.
uniform float breadth = 1.0;
varying vec2 uv_wing;
void vertex() {
	uv_wing = vec2(abs(VERTEX.x), (.8 * VERTEX.z - .6 * VERTEX.y) / breadth);
}

float thread(vec2 p, vec2 a, vec2 b) {
	vec2 d = b-a;
	return length(p-a-d * clamp(dot(p-a,d)/dot(d,d),0.,1.));
}

float star(vec2 p, float radius, float aa) {
	vec2 d = abs(p) / radius;
	// A concave four-point star with an elongated vertical stroke.
	float edge = min(d.x*3.6 + d.y*.8,d.x + d.y*3.6);
	return 1. - smoothstep(1.-aa/radius,1.+aa/radius,edge);
}

void fragment() {
	vec2 p = uv_wing;
	vec2 a = vec2(.82,.24);
	vec2 b = vec2(1.59,.64);
	vec2 c = vec2(2.36,.06);
	vec2 d = vec2(3.14,.62);
	vec2 e = vec2(4.16,-.07);
	float line = min(min(thread(p,a,b),thread(p,b,c)),min(thread(p,c,d),thread(p,d,e)));
	float aa = max(.01,length(fwidth(p))*.62);
	float glyph = max(max(star(p-a,.155,aa),star(p-b,.30,aa)),
		max(star(p-c,.42,aa),max(star(p-d,.255,aa),star(p-e,.19,aa))));
	float wire = 1.-smoothstep(.009,.031+aa,line);
	float sky = 1.-smoothstep(.055,.52,line);
	vec3 enamel = mix(vec3(.017,.061,.25),vec3(.035,.41,.65),smoothstep(-.13,.52,p.y));
	ALBEDO = mix(COLOR.rgb,enamel,sky*.92);
	ROUGHNESS = .47;
	METALLIC = .12;
	EMISSION = vec3(.94,.61,.16)*wire + vec3(1.56,1.50,.93)*glyph
			+ vec3(.02,.09,.22)*sky;
}
