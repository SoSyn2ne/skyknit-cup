shader_type sky;
uniform sampler2D currents : filter_linear_mipmap, repeat_enable;
uniform vec3 toward_sun;

void sky() {
	vec3 d = EYEDIR;
	float y = max(0.,d.y);
	float distance_to_sun = distance(d,toward_sun);
	float aureole = exp(-distance_to_sun*3.6);
	float gold = exp(-y*5.0);
	vec3 gradient = mix(vec3(.021,.053,.170), vec3(.174,.158,.339), exp(-y*2.3));
	gradient = mix(gradient,vec3(2.13,.537,.153),exp(-y*7.2));
	gradient += vec3(1.82,.75,.237)*aureole + vec3(.38,.097,.024)*exp(-y*15.);
	// Layered cirrus and heavy windward cloud bases, wrapped around the dome.
	vec2 u = d.xz/(.15+y*.92) * vec2(.27,.4);
	vec4 a = textureLod(currents,u*.36+vec2(.27,.14),0.);
	vec4 b = textureLod(currents,u*.81 - .053*a.rg,0.);
	vec4 c = textureLod(currents,u*2.19-.064*b.rg,.0);
	float f = .57*a.r + .25*b.r + .16*c.r + .065*c.g;
	float cloud = smoothstep(.389,.558, f + .13*y-.022)*smoothstep(.002,.128,y);
	vec3 shade = mix(vec3(.097,.075,.162),vec3(.39,.182,.229),gold);
	vec3 lit = mix(vec3(.628,.342,.438),vec3(1.98,.58,.211),gold);
	lit += vec3(2.,1.27,.51)*aureole;
	vec3 fringe = mix(lit,shade,smoothstep(.405,.63,f));
	vec3 dome = mix(gradient,fringe,cloud*.94);
	dome += (.49+.51*b.r)*vec3(2.51,1.30,.38)*exp(-distance_to_sun*8.);
	dome += vec3(6.,3.2,.82)*exp(-distance_to_sun*24.);
	dome += (1.-smoothstep(.035,.037,distance_to_sun))*vec3(9.,5.9,2.84);
	COLOR = mix(dome,vec3(.28,.106,.131),smoothstep(-.025,.205,-d.y));
}
