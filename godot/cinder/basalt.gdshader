shader_type spatial;
render_mode cull_disabled;
uniform sampler2D currents : filter_linear_mipmap, repeat_enable;
varying vec4 mixin;
varying vec3 position_ws;
varying float height;
void vertex() {
	mixin = INSTANCE_CUSTOM;
	height = VERTEX.y;
	VERTEX.xz *= 1.+(mixin.y-.61)*smoothstep(.13,.94,height)*.87;
	VERTEX.y += (mixin.x-.5)*.22*VERTEX.x*smoothstep(.51,1.,height);
	position_ws = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment() {
	vec2 uv = position_ws.xz*.044 + position_ws.y*vec2(.013,.009);
	vec4 veins = texture(currents,uv*.52);
	vec4 stone = texture(currents,uv*2.2+veins.rg*.043);
	float facets = .41 + veins.g*.46 + stone.g*.43 + .21*veins.a;
	vec3 base = mix(vec3(.017,.012,.029),vec3(.105,.094,.158),mixin.x*.82);
	base *= facets*(.72+.41*smoothstep(.15,.84,height));
	float rim = smoothstep(.945,1.03,height);
	base += vec3(.03,.039,.061)*rim;
	float glow = (1.-smoothstep(.06,.62,height)) * (.11+.89*mixin.z);
	glow *= (1.-.71*mixin.w);
	float splits = (1.-smoothstep(.002,.068,veins.b))*smoothstep(.49,.67,stone.r);
	EMISSION = (glow*.19 + splits*glow*1.29)*vec3(1.,.106,.019);
	ALBEDO = base;
	ROUGHNESS = .69 + .18*stone.r - rim*.22;
	METALLIC = .11;
}
