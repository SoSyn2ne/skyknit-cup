shader_type spatial;
render_mode world_vertex_coords, specular_disabled;
uniform sampler2D tides : filter_linear_mipmap, repeat_enable;
uniform sampler2D reflections : filter_linear, repeat_disable;
uniform bool mirrored;
uniform vec3 toward_sun;
uniform float seconds;
varying vec3 point;

void vertex() {
	point = VERTEX;
}
void fragment() {
	vec2 p = point.xz;
	vec3 eye = normalize(CAMERA_POSITION_WORLD-point);
	float d = length(VERTEX);
	float edge = 1.-smoothstep(180.,740.,d);
	vec2 uv = (p+vec2(720.,1340.))/1800.;
	float bank = texture(tides,clamp(uv,.001,.999)).r * edge;
	vec2 flow = vec2(.053,.022)*seconds;
	vec2 wave = vec2(.006,.032)*p;
	float swell = texture(tides,wave+flow*.29).b;
	float curl = texture(tides,wave*.63-flow*.43).b;
	vec2 bend = vec2(curl,swell)-.5;
	float caustic = texture(tides,p*.0108+bend*.031-flow*.12).g;
	float net = texture(tides,p.yx*.0076-bend*.04+flow*.14).g;
	float field = texture(tides,p*.0027).b;
	float view = clamp(eye.y,0.,1.);
	float glancing = pow(1.-view,3.);
	float clarity = 1.-smoothstep(32.,153.,d);
	vec3 depth = mix(vec3(.001,.038,.146),vec3(.002,.368,.425),.11+.89*field);
	depth = mix(depth,vec3(.002,.564,.428),smoothstep(.14,.88,bank));
	vec3 floor_color = depth*(.71+curl*.63);
	floor_color += vec3(.024,.45,.36)*(caustic*.63+net*.34)*clarity;
	vec3 sky = mix(vec3(.014,.116,.271),vec3(.12,.48,.697),glancing);
	float coast = texture(tides,clamp(uv-eye.xz*.030 + bend*.022,.001,.999)).r;
	vec3 reflected = mix(sky,vec3(.005,.035,.123),smoothstep(.37,.87,coast));
	if (mirrored) {
		vec2 screen = vec2(SCREEN_UV.x,1.-SCREEN_UV.y);
		vec2 delta = bend*vec2(.051,.131)*(.45+.55*edge);
		reflected = texture(reflections,clamp(screen+delta,.002,.998)).rgb;
	}
	float film = .21+.51*glancing;
	vec3 bounce = reflect(-eye, normalize(vec3(bend.x*.22,1.,bend.y*.18)));
	float sun = pow(max(0.,dot(toward_sun,bounce)),38.);
	float fringe = smoothstep(.914,.982,bank + .18*bend.y + .072*net);
	float ribbon = smoothstep(.52,.78,swell)*(1.-smoothstep(.73,.82,swell));
	vec3 body = mix(floor_color,reflected,film);
	body += vec3(.20,.52,.60)*fringe + vec3(.29,.39,.28)*ribbon*(.19+.55*glancing);
	ALBEDO = body;
	EMISSION = (body*.11 + vec3(1.,.81,.44)*sun*(.19+.86*swell))*(OUTPUT_IS_SRGB ? .095 : 1.);
	ROUGHNESS = .72;
}
