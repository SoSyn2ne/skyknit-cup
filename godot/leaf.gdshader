shader_type spatial;
render_mode cull_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying float sunlight;
varying float is_leaf;

void vertex() {
	vec3 p = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	float phase = dot(p.xz,vec2(.145,.213))+TIME*1.74;
	is_leaf = UV.y < .5 || UV.x < .5 ? 1. : 0.;
	float tip = is_leaf*fract(UV.y*2.);
	float gust = sin(phase)+.3*sin(phase*2.52+p.y*.57);
	VERTEX.xz += vec2(.19,.065)*tip*tip*gust;
	sunlight = is_leaf*(.36+.53*tip+.11*gust);
}

void fragment() {
	vec4 sample_color = texture(atlas,UV);
	float fade = 1.-smoothstep(155.,205.,length(VERTEX));
	ALPHA = sample_color.a*fade;
	ALPHA_SCISSOR_THRESHOLD = .41;
	vec3 tint = sample_color.rgb*COLOR.rgb;
	ALBEDO = tint;
	ROUGHNESS = .89;
	if(!FRONT_FACING) NORMAL = -NORMAL;
	float backlit = max(0.,dot(normalize(mat3(INV_VIEW_MATRIX)*-VIEW),normalize(vec3(-.54,.6,-1.))));
	EMISSION = tint*sunlight*(.12+.62*backlit)*vec3(1.21,1.,.51);
}
