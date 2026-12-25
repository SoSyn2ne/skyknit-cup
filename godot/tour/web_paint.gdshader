shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec3 tint;
uniform vec3 finish;
uniform vec3 light;

void fragment() {
	if (!FRONT_FACING) NORMAL = -NORMAL;
	ALBEDO = COLOR.rgb * tint;
	ROUGHNESS = finish.x;
	METALLIC = finish.y;
	SPECULAR = finish.z;
	EMISSION = light;
}
