shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform float clock;
varying float falloff;
varying float coal;
varying vec2 streak;
varying float distance_fade;
void vertex() {
	vec3 source = MODEL_MATRIX[3].xyz;
	float loft = length(MODEL_MATRIX[1].xyz);
	float size = length(MODEL_MATRIX[0].xyz);
	vec3 drift = MODEL_MATRIX[2].xyz;
	float seed = INSTANCE_CUSTOM.r;
	float speed = (1.9 + INSTANCE_CUSTOM.g*.56) / sqrt(loft);
	float age = fract(seed + clock*speed);
	float tail = VERTEX.y;
	bool ember = INSTANCE_CUSTOM.a>.5;
	float t = max(0.,age-tail*(ember ? .015 : (.016+INSTANCE_CUSTOM.b*.055)));
	float energy = 1.-tail*.72;
	if (ember) {
		energy = (1.-smoothstep(.45,1.,age))*(.65+.35*sin(age*27.+seed*25.));
		drift += vec3(1.6*sin(t*4.+seed*32.),0.,cos(t*7.));
	} else {
		energy *= 1.-smoothstep(.59,1.,age);
	}
	float rise = ember ? t : (4.*t*(1.-t));
	vec3 pos = source + drift*t + vec3(0.,loft*rise,0.);
	vec3 tangent = drift + vec3(0.,loft*(ember?1.:(4.-8.*age)),0.);
	vec3 across = normalize(cross(tangent, CAMERA_POSITION_WORLD-pos));
	pos += across*VERTEX.x*size*(ember ? 1.1 : .85)*energy;
	pos += normalize(tangent)*size*(1.-2.*tail)*energy;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(pos,1.);
	falloff = energy;
	coal = INSTANCE_CUSTOM.b;
	streak = VERTEX.xy;
	distance_fade = smoothstep(6.,18.,length(CAMERA_POSITION_WORLD-pos));
}
void fragment() {
	float edge = 1.-smoothstep(.19,1.,abs(streak.x));
	float head = smoothstep(.0,.135,streak.y)*(1.-smoothstep(.23,.91,streak.y));
	vec3 heat = mix(vec3(1.44,.021,.002),vec3(7.,1.75,.18),edge*head*falloff);
	ALBEDO = heat * (.82+coal*.78);
	ALPHA = edge*falloff*distance_fade*head;
}
