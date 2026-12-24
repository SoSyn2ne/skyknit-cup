shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// The flight and collision code read the same heights as this displaced mesh.
uniform sampler2D relief : filter_linear, repeat_disable;
uniform sampler2D currents : filter_linear_mipmap, repeat_enable;
uniform vec2 origin;
uniform float spacing;
uniform float clock;
varying vec3 place;
varying vec3 slope;
varying float channel;

void vertex() {
	vec3 at = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	vec2 coord = ((at.xz-origin)/spacing+.5)/vec2(textureSize(relief,0));
	vec4 hill = textureLod(relief,coord,0.);
	VERTEX.y = hill.r;
	place = vec3(at.x,hill.r,at.z);
	NORMAL = normalize(vec3(-hill.b,1.,-hill.a));
	slope = NORMAL;
	channel = hill.g;
}

void fragment(){
	vec2 bed = place.xz;
	vec2 tex = bed + place.y * vec2(.57,.78);
	vec4 cliff = texture(currents,tex*.0051);
	vec4 grit = texture(currents,tex*.027+cliff.ab*.023);
	vec4 chip = texture(currents,tex*.107);
	float ledge = sin(place.y*.51 + 7.*cliff.r + 2.1*grit.r);
	float layers = .81+.24*cliff.a+.12*smoothstep(.14,.90,ledge);
	vec3 norm = normalize(slope);
	float crags = 1.-abs(norm.y);
	vec3 ash = mix(vec3(.019,.018,.029),vec3(.093,.083,.126),cliff.r*.68+grit.g*.35);
	ash = mix(ash,vec3(.034,.035,.063),smoothstep(.03,.47,crags)*.81);
	ash *= layers * (.51+.37*cliff.g+.39*grit.r+.3*chip.a);
	float edge = channel + (cliff.g-.5)*1.18 + (grit.r-.5)*.77 + (chip.g-.5)*.34;
	vec3 heat = vec3(0.);
	if(edge > -4.7) {
		// Bound advection time on each of two overlapping flow maps. Without
		// this the slope-dependent distortion keeps growing on later laps.
		vec2 dir = norm.xz + vec2(.024,.138);
		dir /= .54+length(dir);
		vec2 flow = bed + vec2(cliff.r-.5,cliff.a-.4)*7.5;
		float phase = fract(clock*.197);
		float t = (phase-.5)*8.;
		float s = (fract(phase+.5)-.5)*8.;
		float fader = abs(phase-.5)*2.;
		vec4 broad = mix(texture(currents,(flow-dir*t)*.007),texture(currents,(flow-dir*s)*.007+.373),fader);
		vec2 shear = flow*.016+(broad.rg-.5)*.041;
		vec4 curl = mix(texture(currents,shear-dir*t*.022),texture(currents,shear-dir*s*.022+.55),fader);
		vec4 close = texture(currents,bed*.042+curl.rg*.033 - vec2(.011,.023)*clock);
		float cracks = 1.-smoothstep(.017,.146, broad.b+curl.b*.045);
		float sub = 1.-smoothstep(.02,.105,curl.b);
		float f = broad.r*.43 + broad.g*.29 + curl.r*.19 + .09*close.g;
		float fire = f + .18*cracks + .102*sub + (curl.g-.5)*.19;
		float inside = smoothstep(-.063,.068,edge+(fire-.6)*.62);
		float heatline = smoothstep(-1.7,.16,edge);
		float plates = smoothstep(.337,.465,fire+.026*heatline-.089*curl.b);
		vec3 melt = mix(vec3(.57,.009,.002),vec3(3.34,.168,.003),smoothstep(.29,.54,fire));
		melt = mix(melt,vec3(5.44,.96,.013),smoothstep(.485,.711,fire));
		melt = mix(melt,vec3(8.,3.78,.25),smoothstep(.685,.936,fire));
		heat += melt*mix(.021,1.,plates)*inside;
		heat += vec3(.23,.035,.009)*pow(max(0.,1.+min(edge,0.)/4.7),3.)*(.44+cliff.r);
		heat += vec3(.75,.104,.004) * smoothstep(.56,.79,fire) * heatline;
		ash = mix(ash,vec3(.034,.016,.024)*(.45+curl.a),inside);
	}
	vec3 bump = vec3(grit.r+chip.g-1.,0.,grit.g+chip.r-1.);
	NORMAL = normalize((VIEW_MATRIX*vec4(normalize(norm+bump*.29),0.)).xyz);
	ALBEDO = ash;
	EMISSION = heat;
	ROUGHNESS = .82 + chip.a*.16 - smoothstep(-.9,.07,edge)*.26;
}
