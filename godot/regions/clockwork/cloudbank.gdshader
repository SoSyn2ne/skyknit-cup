shader_type spatial;
render_mode unshaded, fog_disabled;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
varying vec3 p;

void vertex() {
	p = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	vec2 uv = p.xz/492.+vec2(TIME*.0012,.05);
	VERTEX.y += textureLod(weather,uv,2.).r*38.;
}

void fragment() {
	vec2 uv = p.xz/492.+vec2(TIME*.0012,.05);
	vec3 n = texture(weather,uv).rgb;
	vec3 b = texture(weather,uv*2.41+n.b*.047+vec2(-TIME*.0009,.019)).rgb;
	float t = .74*n.r+.26*b.r;
	float light = smoothstep(.05,.91,.7*n.g+.3*b.g+.1*(t-.5));
	float ridge = max(0.,n.g-.61)*smoothstep(.23,.61,t);
	vec3 core = mix(vec3(.173,.081,.25),vec3(1.18,.34,.19),smoothstep(.12,.865,t));
	vec3 cloud = mix(core,vec3(1.63,.837,.397),light*.74)+ridge*vec3(.71,.585,.393);
	float horizon = smoothstep(424.,1430.,length(CAMERA_POSITION_WORLD.xz-p.xz));
	ALBEDO = mix(cloud,vec3(1.23,.49,.32),horizon);
}
