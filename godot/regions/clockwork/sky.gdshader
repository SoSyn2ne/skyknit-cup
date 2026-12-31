shader_type sky;
uniform vec3 toward_sun;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;

void sky() {
	vec3 ray = EYEDIR;
	float y = max(0.,ray.y);
	float sun = max(0.,dot(ray,toward_sun));
	vec3 mantle = mix(vec3(1.33,.56,.31),vec3(.145,.219,.64),smoothstep(.0,.395,y));
	mantle = mix(mantle,vec3(.049,.063,.34),smoothstep(.29,.92,y));
	vec2 uv = .163*ray.xz/(y+.118) + vec2(.079,-.00072*TIME);
	vec3 broad = textureLod(weather,uv,.92).rgb;
	vec3 puff = textureLod(weather,uv*2.84+vec2(.054,.00055*TIME),1.42).rgb;
	float body = broad.r*.75+puff.r*.25;
	float light = smoothstep(.08,.96,.65*broad.g+.35*puff.g);
	float cover = smoothstep(.51,.603,body)*(1.-smoothstep(.35,.95,y)*.61);
	float seam = 1.-smoothstep(.47,.591,body);
	vec3 evening = mix(vec3(.53,.213,.399),vec3(2.05,.824,.36),light);
	evening += vec3(.58,.39,.16)*light*seam;
	evening = mix(evening,vec3(.39,.28,.65),smoothstep(.17,.8,y)*.48);
	vec3 air = mix(mantle,evening,cover);
	air = mix(vec3(1.42,.56,.32),air,smoothstep(-.041,.035,ray.y));
	air += vec3(1.32,.72,.25)*(pow(sun,11.)*.53+pow(sun,156.)*1.65);
	COLOR = air + vec3(7.,3.76,1.71)*smoothstep(.99901,.99916,sun);
}
