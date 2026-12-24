shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D reflections: filter_linear_mipmap, repeat_disable;
uniform sampler2D swells: filter_linear_mipmap, repeat_enable;
uniform sampler2D shoal: filter_linear, repeat_disable;
uniform vec3 toward_sun;
varying vec3 surface;
void vertex(){
	surface = VERTEX;
}
void fragment(){
	vec2 p = surface.xz;
	vec3 eye = normalize(CAMERA_POSITION_WORLD-surface);
	float d = length(VERTEX);
	float tide = TIME*.046;
	vec2 ab = vec2(.003,.016)*p;
	vec2 cd = vec2(.019,.082)*p;
	float shore = texture(shoal, (p+vec2(862.,1422.))/vec2(1684.,1944.)).r;
	float swell = texture(swells,ab+vec2(tide*.37,.1)).r;
	float rip = texture(swells,cd+vec2(swell*.034,-tide)).r;
	float wave = texture(swells,vec2(-cd.x,cd.y)*.38+vec2(.003,tide*.7)).r;
	float skin = texture(swells,p*.168+tide*.63).r;
	vec2 slope = vec2(wave-.51,swell*.38+.54*rip+.08*skin-.51);
	float rough = 1.-smoothstep(46.,440.,d);
	vec2 uv = vec2(SCREEN_UV.x,1.-SCREEN_UV.y)+slope*vec2(.065,.29)*(.35+.65*rough);
	vec3 mirror = texture(reflections,clamp(uv,.002,.998)).rgb;
	float strength = .17+.69*pow(1.-clamp(eye.y,0.,1.),2.);
	vec3 blue = mix(vec3(.002,.026,.063),vec3(.021,.138,.224),swell);
	vec3 n = normalize(vec3((wave-.5)*.15,1.,slope.y*.24));
	vec3 drift = reflect(-eye,n);
	vec3 miss = drift-toward_sun;
	float side = dot(miss.xz,vec2(-toward_sun.z,toward_sun.x));
	float sun = exp(-side*side*105.-miss.y*miss.y*6.)*smoothstep(.45,.89,dot(drift,toward_sun));
	float spec = pow(clamp(dot(drift,toward_sun),0.,1.),75.);
	float foam = smoothstep(-6.,1.,shore+skin*2.)*smoothstep(.36,.81,rip+skin*.19);
	// Warm, moving streaks over the irregular tilted wave fronts.
	vec3 shaft = vec3(1.,.278,.009)*sun*(.095+5.5*smoothstep(.43,.69,wave*.31+rip*.71));
	ALBEDO = mix(blue*(1.-strength),vec3(.73,.87,.92),foam);
	EMISSION = min(mirror,vec3(1.93))*strength*vec3(.67,.60,.85)*(1.-sun*.53)+shaft+vec3(.9,.52,.18)*spec*.19+blue*.28+vec3(.18,.31,.37)*foam;
	ROUGHNESS = .29;
	SPECULAR = .013;
}
