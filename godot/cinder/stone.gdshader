shader_type spatial;
render_mode cull_disabled;
uniform sampler2D currents : filter_linear_mipmap, repeat_enable;
varying vec3 pos;
void vertex(){
	pos = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment() {
	vec4 grain = texture(currents,pos.xz*.037+pos.y*.023);
	float row = floor(pos.y*.51);
	float block = fract((pos.x+pos.z*.74)*.29+row*.5);
	float seam = min(abs(fract(pos.y*.51)-.5),abs(block-.5));
	float joint = smoothstep(.016,.044+fwidth(seam),seam);
	ALBEDO = COLOR.rgb*(.64+grain.r*.58+grain.g*.24)*(.60+joint*.4);
	METALLIC = smoothstep(.34,.7,COLOR.r)*.42;
	ROUGHNESS = .84 - METALLIC;
}
