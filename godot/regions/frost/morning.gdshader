shader_type sky;
uniform vec3 toward_sun;
uniform sampler2D clouds: filter_linear_mipmap, repeat_enable;
void sky(){
	vec3 d = EYEDIR;
	float altitude = max(0.,d.y);
	float glow = distance(d,toward_sun);
	vec3 horizon = mix(vec3(1.25,.55,.57),vec3(2.25,1.03,.48),exp(-glow*2.));
	vec3 dome = mix(horizon,vec3(.155,.38,1.18),smoothstep(.02,.53,altitude));
	dome = mix(dome,vec3(.028,.089,.34),smoothstep(.34,.96,altitude));
	vec2 p = d.xz/(altitude+.09)*.22;
	float cloud = textureLod(clouds,p,.6).x;
	float small = textureLod(clouds,p*3.1+vec2(.39),.85).x;
	float pre = textureLod(clouds,p+vec2(.005,.018),.6).x;
	float brush = smoothstep(.527,.715,cloud*.83+small*.26)*smoothstep(.025,.2,altitude);
	vec3 purple = vec3(.38,.29,.67);
	vec3 rose = mix(vec3(1.41,.67,.76),vec3(2.56,1.1,.62),exp(-glow*1.6));
	vec3 pink = mix(purple,rose,clamp(.64+(pre-cloud)*3.1-altitude*.4,.04,.96));
	dome = mix(dome,pink,brush);
	float disk = 1.-smoothstep(.023,.025,glow);
	dome += vec3(1.0,.54,.23)*(1.25*exp(-glow*4.) + 2.2*exp(-glow*14.)+5.*exp(-glow*45.));
	dome += vec3(16.,14.,8.)*disk;
	COLOR = mix(dome,vec3(.09,.21,.42),smoothstep(0.,.48,-d.y));
}
