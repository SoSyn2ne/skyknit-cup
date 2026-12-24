shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
uniform int target = 0;
void fragment(){
	float d = length(VERTEX);
	float live = 1.-step(.25,abs(UV2.x-float(target)));
	float fade = smoothstep(32.,64.,d)*(1.-smoothstep(235.,455.,d));
	float wing = 1.-smoothstep(.58,.9,abs(UV.x));
	float center = 1.-smoothstep(.08,.31,abs(UV.x));
	vec3 ink = vec3(.032,.027,.061);
	vec3 rim = mix(vec3(1.22,.47,.053),vec3(.04,.96,1.19),UV2.y);
	vec3 gold = mix(rim,vec3(2.6,1.91,.76),center);
	ALBEDO = mix(ink,gold*(.64+live*.99),wing);
	ALPHA = mix(.51,1.,live)*fade;
}
