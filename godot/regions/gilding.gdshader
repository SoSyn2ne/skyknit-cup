shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
uniform int target = 0;
void fragment(){
	float d = length(VERTEX);
	float live = 1.0-step(.25,abs(UV2.x-float(target)));
	float fade = smoothstep(21.,48.,d)*(1.-smoothstep(240.,460.,d));
	float ink = smoothstep(.61,.80,abs(UV.x));
	float highlight = 1.-smoothstep(.06,.30,abs(UV.x));
	vec3 honey = vec3(1.8,.58,.012);
	vec3 core = vec3(3.2,2.11,.65);
	if(UV2.y > .5 && UV2.y < 1.5) {
		honey = vec3(.015,.68,.91);
		core = vec3(.72,1.9,2.3);
	}
	vec3 metal = mix(honey,core,highlight);
	ALBEDO = mix(metal*(.48+live),vec3(.024,.008,.035),ink);
	ALPHA = mix(.45,1.,live)*fade;
}
