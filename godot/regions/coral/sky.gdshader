shader_type sky;
uniform vec3 toward_sun;
uniform sampler2D tides : filter_linear_mipmap, repeat_enable;

float cloud(vec2 uv) {
	return textureLod(tides,uv,.64).b*.8 + textureLod(tides,uv*2.87,1.6).b*.2;
}
void sky() {
	vec3 ray = EYEDIR;
	float h = max(0.,ray.y);
	float sun = max(0.,dot(ray,toward_sun));
	vec3 blue = mix(vec3(.53,.79,1.04),vec3(.034,.263,.941),smoothstep(0.,.38,h));
	blue = mix(blue,vec3(.015,.083,.584),smoothstep(.25,1.,h));
	vec2 uv = .125*ray.xz/(h+.09) + vec2(.013,.0009*TIME);
	float billow = cloud(uv);
	float rim = billow-cloud(uv+.013*toward_sun.xz);
	float cover = smoothstep(.50,.57,billow) * (1.-smoothstep(.59,.91,h)*.76);
	vec3 white = mix(vec3(.51,.68,1.),vec3(1.95,1.81,1.76),smoothstep(-.13,.09,rim));
	vec3 air = mix(blue,white,cover);
	air += vec3(1.4,1.1,.74)*(pow(sun,9.)*.28+pow(sun,120.)*.86);
	COLOR = air + vec3(6.5,4.3,2.9)*smoothstep(.99927,.9994,sun);
}
