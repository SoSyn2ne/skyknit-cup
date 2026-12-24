shader_type spatial;
render_mode cull_disabled;
uniform sampler2D base_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D height_map : filter_linear_mipmap, repeat_enable;
uniform bool gilded = false;
varying vec3 world;
varying vec3 face;
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	face = MODEL_NORMAL_MATRIX * NORMAL;
}
void fragment() {
	vec3 n = normalize(face);
	// World-aligned courses follow each facade, including small separate meshes.
	vec3 a = abs(n);
	vec3 u = a.x > max(a.z,a.y) ? vec3(0.,0.,1.) : vec3(1.,0.,0.);
	vec3 v = a.y >= max(a.x,a.z) ? vec3(0.,0.,1.) : vec3(0.,1.,0.);
	vec2 uv = vec2(dot(u,world),dot(v,world))*(gilded ? .112 : .061);
	float near_weight = 1.-smoothstep(32.,96.,length(VERTEX));
	if (near_weight > 0.) {
		vec3 ray = mat3(INV_VIEW_MATRIX)*VIEW;
		float recess = .73-texture(height_map,uv).r;
		uv -= vec2(dot(ray,u),dot(ray,v))*recess*(.004*near_weight)/max(.38,abs(dot(ray,n)));
	}
	vec3 tile = texture(base_map,uv).rgb;
	vec3 orm = texture(orm_map,uv).rgb;
	vec2 bump = texture(normal_map,uv).rg*2.-1.;
	vec3 delta = u*bump.x + v*bump.y;
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*(delta-n*dot(n,delta))*.67);
	AO = orm.r;
	METALLIC = orm.b;
	ROUGHNESS = orm.g;
	vec3 col = COLOR.rgb;
	if (gilded) {
		vec3 gold = mix(col,vec3(.92,.53,.103),.32)*(.57+tile.r*.68);
		ALBEDO = mix(gold,tile*vec3(.4,1.1,1.05),1.-smoothstep(.15,.52,orm.b));
		// The raised gold facets of the solar crest catch a warmer band of light.
		float crown = smoothstep(220.,247.,world.y)*(1.-.92*smoothstep(980.,1060.,-world.z));
		vec2 relief = world.xy-vec2(0.,278.);
		float sheen = pow(.5+.5*cos(atan(relief.y,relief.x)*4.+.7),6.);
		float rim = smoothstep(27.,34.,length(relief));
		ALBEDO *= mix(vec3(1.),vec3(1.28,.86,.33),crown);
		EMISSION = vec3(1.,.48,.055) * crown * (.16+rim*(.32+1.85*sheen)) * col.r;
	} else {
		float pale = smoothstep(.15,.45,col.r)*smoothstep(.08,.23,col.g);
		col = mix(col,vec3(.945,.79,.55),.46*pale);
		float wet = 1.-smoothstep(.2,2.+tile.r,world.y);
		float variation = .974+.038*sin(dot(world,vec3(.21,.43,.15)));
		ALBEDO = col * tile * vec3(1.20,1.23,1.29)*variation * mix(vec3(1.),vec3(.42,.55,.46),wet);
		ROUGHNESS -= wet*.43;
	}
}
