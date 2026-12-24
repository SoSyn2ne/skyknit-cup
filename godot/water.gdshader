shader_type spatial;
render_mode cull_disabled;

uniform sampler2D ripples : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bed : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reflections : source_color, filter_linear, repeat_disable;
uniform sampler2D banks : filter_linear_mipmap, repeat_disable;
uniform sampler2D wind : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 toward_sun;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
}

void fragment() {
	vec2 p = world.xz;
	float t = TIME;
	vec3 eye = normalize(CAMERA_POSITION_WORLD - world);
	float span = length(CAMERA_POSITION_WORLD - world);
	vec3 a = texture(ripples,p/27.+t*vec2(.008,.029)).rgb;
	vec3 b = texture(ripples,mat2(vec2(.68,.73),vec2(-.73,.68))*p/16.+vec2(.017,-.036)*t).rgb;
	vec3 c = texture(ripples,p/63.+vec2(.002,.01)*t).rgb;
	float gust = texture(wind,p/vec2(98.,67.)+vec2(t*.008,t*.019)+c.rg*.06).r;
	float wind_strength = smoothstep(.16,.83,gust);
	vec2 slope = (a.xy-.5)*.065+(b.yx-.5)*.032+(c.xy-.5)*.113;
	slope *= mix(.53,1.27,wind_strength)*(1.-.75*smoothstep(28.,142.,span));
	vec3 wave = normalize(vec3(slope.x,1.,slope.y));
	NORMAL = normalize(mat3(VIEW_MATRIX)*wave);
	float facing = clamp(dot(eye,wave),0.,1.);
	float fresnel = pow(1.-facing,4.);
	// Offset the sampled lake bed along the refracted view ray.
	float shoal = texture(bed,p/136.).g;
	vec2 bank_uv = (p+vec2(601.,1061.))/1536.;
	float bank = texture(banks,bank_uv).r;
	float spring = 1.-smoothstep(.36,1.15,length((p-vec2(470.,-500.))/vec2(54.,89.))+.17*(shoal-.5));
	float depth = mix(1.45 + 3.0*shoal + 2.*smoothstep(18.,90.,-p.x),.22,bank);
	vec2 floor_p = p + refract(-eye,wave,.75).xz * depth * 1.4;
	vec3 rocks = texture(bed,floor_p/20.).rgb;
	vec3 sand = mix(vec3(.14,.29,.25),vec3(.78,.69,.41),rocks.y);
	vec3 substrate = sand * (rocks.r*1.22+.17) * (.53+.65*rocks.b);
	// A pair of submerged inlaid processional borders lead to the condors.
	float track = abs(abs(floor_p.x)-12.);
	vec2 block = fract(floor_p*.64);
	float grout = smoothstep(.025,.065,min(block.x,block.y));
	float border = (1.-smoothstep(1.7,1.76,track)) * (1.-smoothstep(168.,192.,-p.y));
	float diamond = abs(track) + abs(fract(floor_p.y*.15)-.5)*3.6;
	float inlay = max(step(1.39,track),step(.64,diamond)*step(diamond,1.17));
	substrate = mix(substrate,mix(vec3(.04,.25,.25),vec3(3.45,1.35,.22),inlay)*(.54+.65*grout)*rocks.r,border);
	float shafts = texture(ripples,floor_p/32.+slope*.055+t*.008).b + texture(ripples,floor_p.yx/21.-t*.012).b;
	vec3 lagoon = vec3(.003,.196,.24);
	vec3 lake = mix(vec3(.002,.089,.184),lagoon, smoothstep(.02,.34,facing));
	float visible = smoothstep(.075,.50,facing)*(1.-smoothstep(40.,100.,span))*exp(-depth*.104);
	vec3 shallow = substrate*vec3(.22,.73,.57) + vec3(.0,.098,.103);
	float foam = smoothstep(.35,.85,bank+.24*(shafts-1.)) * smoothstep(.54,1.31,shafts);
	// The pale apron of sediment below the falls is visible from the crest.
	if (p.x > 296. && p.y < -520.) {
		vec2 basin = (p-vec2(615.,-957.))/vec2(205.,330.);
		float pool = 1.-smoothstep(.75,1.16,length(basin));
		float bars = texture(bed,p/230.+c.rg*.052).g;
		float shelf = smoothstep(.16,.91,bars+.12*shoal+.12*cos(basin.y*13.+basin.x*6.+bars*5.));
		lake = mix(lake,mix(vec3(.003,.135,.21),vec3(.027,.37,.34),shelf),pool);
		float current = length((p-vec2(628.,-926.))/vec2(75.,155.));
		foam = max(foam,.52*(1.-smoothstep(.18,1.14,current))*smoothstep(.91,1.59,shafts+bars*.32));
	}
	lake = mix(lake,vec3(.003,.38,.21),spring);
	shallow += vec3(.0,.17,.046)*spring;
	vec2 mirror_uv = vec2(SCREEN_UV.x,1.-SCREEN_UV.y)+slope*vec2(.13,.29);
	vec3 reflection = texture(reflections,mirror_uv).rgb;
	float amount = .085+.49*pow(1.-facing,2.4);
	ALBEDO = mix(lake,shallow*(.74+shafts*.8),visible)*(1.-amount);
	ALBEDO = mix(ALBEDO,vec3(.65,.93,.85),foam*.83);
	vec3 ray = reflect(-eye,wave);
	// Separate the width across the reflection from its reach toward the rider.
	vec3 miss = ray - toward_sun;
	float crosswind = dot(miss.xz,vec2(-toward_sun.z,toward_sun.x));
	float streak = exp(-crosswind*crosswind*145.-miss.y*miss.y*19.) * smoothstep(.45,.9,dot(ray,toward_sun));
	float glint = streak*(.26+3.45*smoothstep(.72,1.36,shafts)*(.3+wind_strength));
	EMISSION = min(reflection,vec3(2.2))*amount + vec3(.0,.094,.119)*(.56+visible*.4)
		+ vec3(.09,.16,.29)*fresnel*.18 + vec3(1.,.58,.22)*glint;
	ROUGHNESS = mix(.21,.34,wind_strength);
	SPECULAR = .045;
}
