shader_type spatial;
render_mode cull_disabled, unshaded, depth_draw_never;

uniform sampler2D eddies : filter_linear_mipmap, repeat_enable;
uniform bool ground = false;
varying vec2 offset;

void vertex() {
	offset = MODEL_MATRIX[3].xz * .217;
}

void fragment() {
	vec2 p = UV*2.-1.;
	vec2 flow = ground ? -normalize(p+vec2(.0001)) : vec2(-.31,1.);
	vec2 uv = UV*vec2(.66,.33) + offset;
	float billow = texture(eddies,uv + flow*TIME*.069).r;
	float wisp = texture(eddies,uv*2.71 + flow*TIME*.156 + billow*.069).r;
	float mist = .65*billow + .35*wisp;
	float micro = texture(eddies,uv*6.4 + flow*TIME*.326).r;
	if (ground) {
		// Broad impact line, breaking into irregular rings downstream.
		float d = length(vec2(max(abs(p.x)-.34,0.)*1.5,p.y));
		float r = d + .49*(mist-.5) + .11*(micro-.5);
		float ring = smoothstep(.76,1.,cos(r*32.-TIME*3.1));
		float foam = 1.-smoothstep(.12,.67,r);
		float fading = 1.-smoothstep(.59,.99,d);
		ALBEDO = mix(vec3(.06,.4,.43),vec3(.69,.83,.89),smoothstep(.29,.65,wisp+.29*foam));
		ALPHA = fading*min(1., .88*foam + ring*.46 + .37*micro);
	} else {
		float d = length(vec2(p.x,(1.-UV.y)*.97));
		float envelope = 1.-smoothstep(.5,1.,d);
		float air = smoothstep(.26,.67, mist + .1*micro - .23*(1.-UV.y));
		float flecks = smoothstep(.76,.83,micro)*smoothstep(.38,.62,billow);
		ALBEDO = vec3(.69,.79,.84) * (.71+.48*wisp);
		ALPHA = envelope * min(1.,.84*air + flecks);
	}
}
