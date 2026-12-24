shader_type sky;

uniform sampler2D panorama : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 toward_sun;

void sky() {
	// Mirror the lateral view behind the player, fade smoothly into the zenith.
	vec3 d = EYEDIR;
	float azimuth = atan(d.x, max(abs(d.z), 0.0001));
	float h = asin(clamp(d.y, -1., 1.));
	vec2 uv = vec2(0.50 + azimuth / PI, 0.928 - h * 1.52);
	vec3 plate = textureLod(panorama, clamp(uv, vec2(.001), vec2(.999)), .0).rgb;
	float r = distance(d,toward_sun);
	float haze = exp(-max(0.,h)*4.6);
	float cloud = smoothstep(.12,.83,plate.r);
	vec3 clear = mix(vec3(.036,.093,.315),vec3(.91,.41,.243),haze);
	vec3 lit = mix(vec3(.48,.38,.56),vec3(1.95,1.27,.73),cloud);
	vec3 dome = mix(clear+plate*vec3(.19,.29,.43),lit,smoothstep(.09,.82,plate.r));
	dome = mix(dome,vec3(.067,.139,.34),smoothstep(.44,.74,h));
	float corona = .65*exp(-r*3.2)+1.4*exp(-r*10.)+2.6*exp(-r*37.);
	float disc = 1.-smoothstep(.022,.0245,r);
	COLOR = dome+vec3(1.,.58,.22)*corona+vec3(8.,6.,3.5)*disc;
	COLOR = mix(COLOR,vec3(.15,.205,.32),smoothstep(.0,.23,-h));
}
