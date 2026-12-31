shader_type spatial;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
varying vec3 p;

void vertex() {
	p = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment() {
	vec2 plane = vec2(p.x+.78*p.z,p.y+.135*p.x);
	float crease = texture(weather,plane*vec2(.031,.012)).b;
	vec2 scale = plane*vec2(.028,.041)+vec2(crease*.071);
	float grain = texture(weather,scale).b;
	float vein = smoothstep(.67,.81,grain);
	vec3 mineral = COLOR.rgb*(.29+crease*.84+grain*.47);
	mineral += vec3(.106,.05,.063)*vein*smoothstep(.35,.9,crease);
	mineral *= .73+.27*smoothstep(.29,.38,crease+.12*grain);
	vec2 paving = p.xz*vec2(.37,.72);
	paving.x += floor(paving.y)*.5;
	vec2 joints = smoothstep(vec2(.0),vec2(.057)+fwidth(paving),abs(fract(paving)-.5));
	float path = mix(.76+.24*joints.x*joints.y,1.,smoothstep(.05,.51,fwidth(paving.y)));
	float horizontal = smoothstep(.91,.99,abs((INV_VIEW_MATRIX*vec4(NORMAL,0.)).y));
	mineral = mix(mineral,mix(vec3(.178,.073,.085),vec3(.514,.304,.215),grain)*path,horizontal);
	float mist = 1.-smoothstep(16.,100.,p.y+crease*16.);
	ALBEDO = mix(mineral,vec3(.91,.344,.23),mist*.56);
	EMISSION = mist*vec3(.14,.072,.066);
	ROUGHNESS = .875;
}
