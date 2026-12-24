shader_type spatial;
render_mode cull_disabled;
uniform sampler2D base_map : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : repeat_enable, filter_linear_mipmap;
uniform sampler2D orm_map : repeat_enable, filter_linear_mipmap;
uniform sampler2D height_map : repeat_enable, filter_linear_mipmap;
varying vec3 world;
void vertex() {
	world = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
vec3 triplanar(sampler2D atlas, vec3 uv, vec3 weights) {
	return texture(atlas,uv.zy).rgb*weights.x + texture(atlas,uv.xz).rgb*weights.y
		+ texture(atlas,uv.xy).rgb*weights.z;
}
void fragment() {
	vec3 face = mat3(INV_VIEW_MATRIX)*NORMAL;
	vec3 n = abs(face);
	vec3 w = pow(n, vec3(4.));
	w /= max(.001, w.x+w.y+w.z);
	vec3 uv = world*.019;
	float h = texture(height_map,world.xz*.004).r;
	uv.y += h*.19;
	vec3 a = triplanar(base_map,uv,w);
	vec3 orm = texture(orm_map,uv.zy).rgb*w.x + texture(orm_map,uv.xz).rgb*w.y
		+ texture(orm_map,uv.xy).rgb*w.z;
	float grass = smoothstep(.45,.85,n.y+h*.21);
	vec3 tint = mix(vec3(.20,.164,.132),vec3(.133,.216,.062),grass);
	vec3 shore = mix(COLOR.rgb,tint,smoothstep(0.,6.,world.y+a.g*4.));
	float wet = 1.-smoothstep(.1,1.3+h,world.y);
	ALBEDO = shore*(.19+1.48*a)*(.82+.34*h)*(1.-wet*.38);
	AO = orm.r;
	ROUGHNESS = orm.g-wet*.39;
	METALLIC = orm.b;
	if (length(VERTEX)<500.) {
		vec2 dx = texture(normal_map,uv.zy).rg*2.-1.;
		vec2 dy = texture(normal_map,uv.xz).rg*2.-1.;
		vec2 dz = texture(normal_map,uv.xy).rg*2.-1.;
		vec3 delta = vec3(0.,dx.y,dx.x)*w.x+vec3(dy.x,0.,dy.y)*w.y+vec3(dz,0.)*w.z;
		NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*(delta-face*dot(face,delta))*.79);
	}
}
